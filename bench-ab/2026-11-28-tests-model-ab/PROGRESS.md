# PROGRESS (interim, 2026-11-28/29)
- bench/ missing -> real replay of merged units: 14 mom_site TS units (jest), inventory in bench-ab/inventory.json.
- Turn 1 batch DONE: 34 runs (S1 x14, S2 x14, O2 x6), 0 failures, all red_on_base=true. T1 spend $17.94 (limit $60).
- Scoring running (bench-ab/score_all.py, 2 workers): validity on merged tip, red on base, R-coverage, mutation (same mutants for all arms, killable-by-any denominator).
- Then: aggregate.py -> results_table.md, REPORT.md.

- 2026-11-29: scoring done (mutation recomputed with baseline-aware kills). REPORT.md written. Spend $17.94.
