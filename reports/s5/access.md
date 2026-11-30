# Study 5 comparisons

A flaw caused failures here when at least 8 of 10 flawed runs fail and at least 8 of 10 fixed runs succeed. This is a design choice, not a significance test.

| Comparison | Flawed runs that failed | Fixed runs that succeeded | Verdict |
|---|---|---|---|
| Link form, .md target | 10 of 10 | 10 of 10 | caused failures here |
| Link form, page target | 10 of 10 | 10 of 10 | caused failures here |
| Text needs JavaScript | 10 of 10 | 10 of 10 | caused failures here |
| Copy linked only in the header | 10 of 10 | 10 of 10 | caused failures here |

## Link versions (no pass rule)

| Version | Succeeded |
|---|---|
| links-relative-md | 0 of 10 |
| links-relative-page | 0 of 10 |
| links-absolute-md | 10 of 10 |
| links-absolute-page | 10 of 10 |

## Where each version stopped

| Version | success | opened | read | answered | unknown |
|---|---|---|---|---|---|
| links-relative-md | 0 | 10 | 0 | 0 | 0 |
| links-relative-page | 0 | 10 | 0 | 0 | 0 |
| links-absolute-md | 10 | 0 | 0 | 0 | 0 |
| links-absolute-page | 10 | 0 | 0 | 0 | 0 |
| text-in-html | 10 | 0 | 0 | 0 | 0 |
| text-js-only | 0 | 0 | 10 | 0 | 0 |
| text-js-md-head | 0 | 0 | 10 | 0 | 0 |
| text-js-md-visible | 10 | 0 | 0 | 0 | 0 |

## Runs that ended in an error or a timeout

None.

Read every failed answer before you report it. The scorer needs an exact answer.
