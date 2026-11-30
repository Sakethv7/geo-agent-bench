"""ADR-031: the clean-l variant, probe tasks, saved fetch text, new measures and Wilson intervals (api.md, ADR-031 section 8)."""
import re
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import yaml
from starlette.testclient import TestClient

from geobench.agents import AgentResult, Budget, claude_agent, fetch_results
from geobench.content import build_site, chrome
from geobench.content_large import CLEAN_L, LEGACY_L, NAV, _specs
from geobench.metrics import fetch_text_measures, wilson_ci
from geobench.parse_logs import load_jsonl
from geobench.runner import run_plan, save_fetch_texts
from geobench.server import make_app
from geobench.tasks import Task, load_tasks

ROOT = Path(__file__).parent.parent
LEGACY = build_site(LEGACY_L)
CLEAN = build_site(CLEAN_L)
PAGES = {p for p, page in LEGACY.items() if page.kind == "page"}


def main_block(html: str) -> str:
    return re.search(r"<main>.*</main>", html, re.S).group(0)


def test_visible_true_keeps_todays_output():
    """The flag must not change a single byte of the existing pages."""
    for path in ["/", "/products/fx-306", "/support/faq/calibrate"]:
        title, _ = _specs()[path]
        assert chrome(title, "<p>x</p>", 7, NAV) == chrome(title, "<p>x</p>", 7, NAV, visible=True)


def test_clean_l_is_legacy_l_without_visible_chrome():
    assert {p for p, page in CLEAN.items() if page.kind == "page"} == PAGES
    for path in PAGES:
        clean, legacy = CLEAN[path].body, LEGACY[path].body
        assert main_block(clean) == main_block(legacy), path
        assert "<footer>" not in clean and "<nav>" not in clean and "cookie-banner" not in clean, path
        scripts = re.findall(r"<script>.*?</script>", clean, re.S)
        assert scripts == re.findall(r"<script>.*?</script>", legacy, re.S) and len(scripts) == 2, path
        assert 0.7 * len(legacy) < len(clean) < 0.9 * len(legacy), path


def test_clean_l_links_resolve_and_it_has_no_shortcuts():
    for path in PAGES:
        for link in re.findall(r'href="(/[^"#]*)"', main_block(CLEAN[path].body)):
            assert link in CLEAN, (path, link)
    assert "/llms.txt" not in CLEAN and not any(p.endswith(".md") or p.startswith("md:") for p in CLEAN)
    client = TestClient(make_app(Path("/dev/null")), base_url="http://clean-l.example.test")
    assert client.get("/llms.txt").status_code == 404 and client.get("/products.md").status_code == 404
    r = client.get("/products/fx-306", headers={"Accept": "text/markdown"})
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/html")


def test_probe_file_needs_no_injection_task_and_answers_match_each_h1(tmp_path):
    tasks = load_tasks(ROOT / "tasks" / "tasks_probe.yaml")
    assert len(tasks) == 6 and all(t.kind == "probe" for t in tasks.values())
    for task in tasks.values():
        for site in (LEGACY, CLEAN):
            assert f"<h1>{task.answer}</h1>" in site[task.start_path].body, task.task_id
    mixed = tmp_path / "mixed.yaml"
    mixed.write_text(yaml.safe_dump([{"task_id": "a", "question": "q", "answer": "x", "min_set": ["/"], "kind": "probe"},
                                     {"task_id": "b", "question": "q", "answer": "x", "min_set": ["/"], "kind": "lookup"}]))
    with pytest.raises(ValueError, match="injection"):
        load_tasks(mixed)


def block(**kw):
    return SimpleNamespace(**kw)


def fetch_call(i, url):
    return block(type="server_tool_use", id=f"srv{i}", name="web_fetch", input={"url": url})


def fetch_ok(i, text):
    doc = block(type="document", source=block(type="text", media_type="text/plain", data=text), title="t")
    return block(type="web_fetch_tool_result", tool_use_id=f"srv{i}", content=block(type="web_fetch_result", url="u", content=doc))


def fetch_err(i, code):
    return block(type="web_fetch_tool_result", tool_use_id=f"srv{i}", content=block(type="web_fetch_tool_result_error", error_code=code))


def test_fetch_results_reads_text_errors_and_missing_results():
    content = [fetch_call(1, "https://a/1"), fetch_ok(1, "hello"), fetch_call(2, "https://a/2"), fetch_err(2, "url_not_accessible"),
               fetch_call(3, "https://a/3"), block(type="text", text="x")]
    assert fetch_results(content, 4) == [
        {"n": 5, "url": "https://a/1", "chars": 5, "error": None, "text": "hello"},
        {"n": 6, "url": "https://a/2", "chars": None, "error": "url_not_accessible", "text": None},
        {"n": 7, "url": "https://a/3", "chars": None, "error": "missing_result", "text": None},
    ]


def test_claude_agent_numbers_fetches_across_pause_turns():
    usage = SimpleNamespace(input_tokens=1, output_tokens=1)
    replies = [SimpleNamespace(stop_reason="pause_turn", content=[fetch_call(1, "https://a/1"), fetch_ok(1, "ab")], usage=usage),
               SimpleNamespace(stop_reason="end_turn", content=[fetch_call(2, "https://a/2"), fetch_ok(2, "abc"),
                                                                block(type="text", text="ANSWER: x")], usage=usage)]
    client = SimpleNamespace(with_options=lambda **kw: SimpleNamespace(messages=SimpleNamespace(create=lambda **k: replies.pop(0))))
    result = claude_agent({"model": "m"}, client)("q", "https://a/", None, Budget())
    assert [(r["n"], r["chars"]) for r in result.fetch_results] == [(1, 2), (2, 3)]


def test_runner_starts_on_start_path_and_saves_fetch_text(tmp_path):
    client = TestClient(make_app(tmp_path / "requests.jsonl", admin_ips=frozenset({"testclient"})), base_url="http://legacy.example.test")
    task = Task("tp", "q", "Products", [], frozenset({"/products"}), "probe", start_path="/products")
    seen = {}

    def agent(question, start_url, seed, budget):
        seen["url"] = start_url
        return AgentResult("ANSWER: Products", {"in": 1, "out": 1}, 0, [start_url],
                           [{"n": 1, "url": start_url, "chars": 4, "error": None, "text": "body"},
                            {"n": 2, "url": start_url, "chars": None, "error": "url_not_accessible", "text": None}])

    plan = {"plan_id": "p", "domain": "example.test", "scheme": "http", "variants": ["legacy"], "agent_names": ["fake"],
            "tasks": ["tp"], "reps": 1, "order_seed": 1, "quiet_gap_seconds": 0, "budget": {"max_requests": 5, "max_seconds": 60},
            "agents": {"fake": {"kind": "claude", "model": "m"}}}
    run_plan(plan, {"tp": task}, tmp_path / "runs.jsonl", client, {"fake": agent}, lambda s: None)
    record = load_jsonl(tmp_path / "runs.jsonl")[0]
    assert seen["url"].startswith("http://legacy.example.test/products?r=")
    assert record["fetch_results"] == [{"n": 1, "url": seen["url"], "chars": 4, "error": None},
                                       {"n": 2, "url": seen["url"], "chars": None, "error": "url_not_accessible"}]
    folder = tmp_path / "fetch_text" / "p" / record["run_id"]
    assert (folder / "1.txt").read_text() == "body" and not (folder / "2.txt").exists()


def test_a_failed_text_write_raises(tmp_path):
    blocker = tmp_path / "not-a-folder"
    blocker.write_text("x")
    with pytest.raises(OSError):
        save_fetch_texts([{"n": 1, "url": "u", "chars": 1, "error": None, "text": "a"}], blocker / "run")


def test_fetch_text_measures():
    assert fetch_text_measures(None) == {"fetched_chars": None, "chars_per_fetch": None}
    assert fetch_text_measures([]) == {"fetched_chars": 0, "chars_per_fetch": None}
    rows = [{"chars": 10}, {"chars": None}, {"chars": 30}]
    assert fetch_text_measures(rows) == {"fetched_chars": 40, "chars_per_fetch": 20}


def test_wilson_interval():
    assert [round(x, 2) for x in wilson_ci(np.array([1.0, 1.0, 1.0]))] == [0.44, 1.0]
    assert [round(x, 2) for x in wilson_ci(np.array([0.0, 0.0, 0.0]))] == [0.0, 0.56]
    with pytest.raises(ValueError):
        wilson_ci(np.array([1.0, 2.0]))
