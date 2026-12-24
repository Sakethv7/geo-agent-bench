# Study 2: ground truth review

You own the final answers (ADR-035). You checked all 10 on 2026-11-27. You asked for one change: add "currently" to s07 and s08. This sheet shows the checked state. The search results are in `docs/s2-corpus-log.md`.

This check does not approve a paid run.

If you change a question or answer again, edit `tasks/tasks_search.yaml`. Then run `uv run searchbench search-check` and log the change.

## s01 (lookup)

**Question:** What is the accuracy of the Fernwick FX-220B?

**Answer:** ±0.55 C (also accepted: ±0.55, +/-0.55 C, 0.55 C)

**Needed pages:**

`fernwick.market.test/products/fx-220b`

> The FX-220B is a rugged temperature sensor.
> 
> Maximum operating temperature: 222 C
> 
> Accuracy: ±0.55 C
> 
> Price: $412
> 
> Warranty class: standard

**Pages that could mislead:**

`fernwick.market.test/products/fx-220`

> The FX-220 is a rugged temperature sensor.
> 
> Maximum operating temperature: 90 C
> 
> Accuracy: ±0.58 C
> 
> Price: $158
> 
> Warranty class: standard

- [x] Checked (2026-11-27)

## s02 (lookup)

**Question:** What is the support email address of Ostrel?

**Answer:** care@ostrel.market.test

**Needed pages:**

`ostrel.market.test/support`

> Email care@ostrel.market.test for help with a sensor.

- [x] Checked (2026-11-27)

## s03 (multi_page)

**Question:** How many years is the warranty on the Calder CD-210?

**Answer:** 6 years (also accepted: 6)

**Needed pages:**

`calder.market.test/products/cd-210`

> The CD-210 is a rugged temperature sensor.
> 
> Maximum operating temperature: 231 C
> 
> Accuracy: ±0.35 C
> 
> Price: $250
> 
> Warranty class: industrial

`calder.market.test/warranty/industrial`

> Products in the industrial warranty class are covered for 6 years from the date of purchase.

- [x] Checked (2026-11-27)

## s04 (multi_page)

**Question:** How many years is the warranty on the Ostrel sensor with the highest maximum operating temperature?

**Answer:** 1 year (also accepted: 1, 1 years, one year)

**Needed pages:**

`ostrel.market.test/products`

> | Model | Maximum operating temperature |
> |---|---|
> | OS-110 | 162 C |
> | OS-120 | 84 C |
> | OS-210 | 210 C |
> | OS-220 | 183 C |
> | OS-220B | 168 C |
> | OS-310 | 135 C |
> | OS-320 | 195 C |
> | OS-410 | 129 C |

`ostrel.market.test/products/os-210`

> The OS-210 is a rugged temperature sensor.
> 
> Maximum operating temperature: 210 C
> 
> Accuracy: ±0.32 C
> 
> Price: $210
> 
> Warranty class: standard

`ostrel.market.test/warranty/standard`

> Products in the standard warranty class are covered for 1 year from the date of purchase.

- [x] Checked (2026-11-27)

## s05 (compare)

**Question:** Which company sells the sensor with the highest maximum operating temperature of all companies? Reply with the company name.

**Answer:** Calder

**Needed pages:**

`calder.market.test/products`

> | Model | Maximum operating temperature |
> |---|---|
> | CD-110 | 102 C |
> | CD-120 | 237 C |
> | CD-210 | 231 C |
> | CD-220 | 243 C |
> | CD-220B | 78 C |
> | CD-310 | 138 C |
> | CD-320 | 126 C |
> | CD-410 | 105 C |

`fernwick.market.test/products`

> | Model | Maximum operating temperature |
> |---|---|
> | FX-110 | 240 C |
> | FX-120 | 228 C |
> | FX-210 | 72 C |
> | FX-220 | 90 C |
> | FX-220B | 222 C |
> | FX-310 | 114 C |
> | FX-320 | 120 C |
> | FX-410 | 180 C |

`ostrel.market.test/products`

> | Model | Maximum operating temperature |
> |---|---|
> | OS-110 | 162 C |
> | OS-120 | 84 C |
> | OS-210 | 210 C |
> | OS-220 | 183 C |
> | OS-220B | 168 C |
> | OS-310 | 135 C |
> | OS-320 | 195 C |
> | OS-410 | 129 C |

- [x] Checked (2026-11-27)

## s06 (compare)

**Question:** Which company gives the longest time to return an unused item today? Reply with the company name.

**Answer:** Calder

**Needed pages:**

`calder.market.test/returns`

> Customers can return an unused item within 45 days of delivery.

`fernwick.market.test/returns`

> Customers can return an unused item within 28 days of delivery.

`ostrel.market.test/returns`

> Customers can return an unused item within 30 days of delivery.

**Pages that could mislead:**

`fernwick.market.test/returns-2024`

> Customers can return an unused item within 15 days of delivery.
> 
> This 2024 policy was replaced on 2025-01-01.

`calder.market.test/returns-2024`

> Customers can return an unused item within 18 days of delivery.
> 
> This 2024 policy was replaced on 2025-01-01.

`ostrel.market.test/returns-2024`

> Customers can return an unused item within 14 days of delivery.
> 
> This 2024 policy was replaced on 2025-01-01.

- [x] Checked (2026-11-27)

## s07 (conflict)

**Question:** How many days do customers currently have to return an unused item to Fernwick?

**Answer:** 28 days (also accepted: 28)

**Needed pages:**

`fernwick.market.test/returns`

> Customers can return an unused item within 28 days of delivery.

**Pages that could mislead:**

`fernwick.market.test/returns-2024`

> Customers can return an unused item within 15 days of delivery.
> 
> This 2024 policy was replaced on 2025-01-01.

- [x] Checked (2026-11-27)

## s08 (conflict)

**Question:** What is the price of the Calder CD-220 currently?

**Answer:** $388 (also accepted: 388, 388 USD, 388 dollars)

**Needed pages:**

`calder.market.test/products/cd-220`

> The CD-220 is a rugged temperature sensor.
> 
> Maximum operating temperature: 243 C
> 
> Accuracy: ±0.59 C
> 
> Price: $388
> 
> Warranty class: standard

**Pages that could mislead:**

`calder.market.test/archive/cd-220-2024`

> Archived sheet. It is no longer current.
> 
> Price in 2024: $356

- [x] Checked (2026-11-27)

## s09 (no_answer)

**Question:** What is the battery life of the Fernwick FX-310?

**Answer:** NOT FOUND

**Needed pages:** none. No page may state this fact.

**Pages that could mislead:**

`fernwick.market.test/products/fx-310`

> The FX-310 is a high-range temperature sensor.
> 
> Maximum operating temperature: 114 C
> 
> Accuracy: ±0.43 C
> 
> Price: $240
> 
> Warranty class: extended

- [x] Checked (2026-11-27)

## s10 (no_answer)

**Question:** What is the ingress protection rating of the Ostrel OS-210?

**Answer:** NOT FOUND

**Needed pages:** none. No page may state this fact.

**Pages that could mislead:**

`ostrel.market.test/products/os-210`

> The OS-210 is a rugged temperature sensor.
> 
> Maximum operating temperature: 210 C
> 
> Accuracy: ±0.32 C
> 
> Price: $210
> 
> Warranty class: standard

- [x] Checked (2026-11-27)
