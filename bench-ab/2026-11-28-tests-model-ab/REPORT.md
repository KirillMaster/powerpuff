# A/B: Turn 1 (acceptance tests) Sonnet vs Opus — replay of real merged units, 2026-11-28

## Method
- bench/ from 2026-11-19 does not exist (no git history, no PC copy) -> replay of 14 REAL merged powerpuff units (mom_site / mom_site-021, TS frontend, jest; runs 2026-11-24/25). No Python/TS-other repos had merged units with retained forge dirs (trador/ucp/L2 = .NET, skipped).
- Arm O = Opus frozen acceptance tests at the unit's merged tip (from the original run; cost = by_stage plain-tests*). Arm S = fresh Sonnet Turn 1 at the unit base sha, k=2 (S1,S2): `forge_run.py <spec> --engine plain --model opus --model-tests sonnet --max-usd 3 --assume-defaults` with plain_build patched to stop after tests (bench-ab/bench_t1.py, powerpuff untouched; profile reduced to fe-typecheck+fe-tests, node_modules junction). Arm O2 = fresh Opus Turn 1 (`--model opus`) on 6 units = Opus-vs-Opus noise reference.
- Worktrees: D:/Pet/bob-pipeline/bench-ab/wt/. Scripts: bench-ab/*.py (not committed, no branch created; bob-pipeline is untouched in git).
- Scoring: validity = share of tests passing on the merged implementation; red-proof = suite fails on base; coverage = spec R/FR/AS/AC ids named in tests; mutation = regex operator-flip/string/boolean mutants on lines added by the unit (<=24 per unit, same mutants for all arms), kill counted only for tests that passed on unmutated merged code, denominator = mutants killed by any arm (equivalent-mutant control).

## Per unit (S = mean of S1,S2)
| unit | valid O | valid S | red O | red S | cov O | cov S | mut O | mut S | $ O | $ S | s S |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 20261124-F1a | 1.00 | 0.94 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.46 | 0.83 | 0.36 | 308.65 |
| 20261124-F1b | 1.00 | 0.95 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.79 | 0.37 | 444.95 |
| 20261124-F2 | 1.00 | 0.83 | 1.00 | 1.00 | 1.00 | 1.00 | 0.91 | 0.86 | 0.88 | 0.70 | 385.00 |
| 20261124-F3b | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.67 | 0.67 | 0.98 | 0.56 | 391.95 |
| 20261124-F4 | 1.00 | 0.93 | 1.00 | 1.00 | 1.00 | 1.00 | 0.93 | 0.54 | 1.13 | 0.57 | 397.85 |
| 20261124-F5a | 1.00 | 0.76 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.59 | 0.67 | 0.38 | 313.75 |
| 20261124-F6 | 1.00 | 0.73 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.71 | 1.21 | 0.49 | 425.90 |
| 20261124-F7 | 1.00 | 0.90 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.54 | 0.96 | 0.50 | 329.30 |
| 20261124-U3 | 1.00 | 0.92 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.58 | 1.09 | 0.26 | 228.95 |
| 20261124-U5b | 1.00 | 0.50 | 1.00 | 1.00 | 1.00 | 1.00 | 0.88 | 0.50 | 0.92 | 0.39 | 265.75 |
| 20261124-U7 | 1.00 | 0.60 | 1.00 | 1.00 | 1.00 | 1.00 | 0.95 | 0.29 | 1.08 | 0.50 | 529.85 |
| 20261125-F1 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.79 | 0.87 | 0.29 | 207.65 |
| 20261125-F3 | 1.00 | 0.92 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.93 | 1.25 | 0.57 | 443.60 |
| 20261125-AU3 | 1.00 | 0.50 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.92 | 0.30 | 443.25 |

| metric | n | mean delta S-O | 95% CI (bootstrap over units) | Opus-vs-Opus mean abs diff (n) | S1-vs-S2 mean abs diff |
|---|---|---|---|---|---|
| valid | 14 | -0.179 | [-0.272, -0.096] | 0.107 (6) | 0.158 |
| red | 14 | +0.000 | [+0.000, +0.000] | 0.000 (6) | 0.000 |
| cov | 14 | +0.000 | [+0.000, +0.000] | 0.000 (6) | 0.000 |
| mut | 14 | -0.277 | [-0.391, -0.162] | 0.264 (6) | 0.150 |
| cost | 14 | -0.525 | [-0.610, -0.439] | - | 0.090 |

Noise references (mean abs diff): Opus-vs-Opus (O2 vs O, n=6) valid 0.107, mut 0.264; S1-vs-S2 valid 0.158, mut 0.150.

## Fair comparison on the 6 units with an O2 rerun
| metric | S - O2 (mean, 95% CI) | O2 - O (selection bias of frozen Opus) |
|---|---|---|
| validity | -0.040 [-0.119, +0.042] | -0.107 [-0.232, -0.009] |
| mutation | -0.174 [-0.329, +0.013] | -0.153 [-0.353, +0.071] |

## Findings
- Coverage of spec ids: 1.00 in all arms (no unit loses a requirement) ; red-proof: 100% in all arms, driver red_on_base true in 34/34 runs; 0 failed runs.
- Opus frozen suite is biased upward: the production code was written to pass exactly it (valid=1.00 by construction), and Opus rerun O2 scores 0.107 lower on validity and 0.15 lower on mutation than its own frozen twin. Use S vs O2 as the honest reference.
- Sonnet writes fewer tests (17 vs 28 per unit) and in 12/14 units at least one of its two suites fails on the merged implementation (mostly interface/selector choices differing from the code built for Opus tests, partly real spec misreads - not separated).
- Mutation: Sonnet -17 pp vs O2 (CI touches 0), -28 pp vs frozen O (CI [-39,-16]). Weak-test units: U7 (0.29 vs 0.95), F1a, F4, F7, U3.
- Cost (Turn 1): Opus $0.97/unit (original) / $0.91 (O2) vs Sonnet $0.47 (-52%), wall 5-9 min both. Week extrapolation: ~-$480 of $936.

## Verdict: KEEP OPUS (rule not met); with honest reference = inconclusive-leaning-negative
Rule (switch if validity and coverage not worse beyond noise AND mutation delta >= -3 pp): coverage OK; validity within noise vs O2 (-0.04); mutation -17 pp (vs O2) / -28 pp (vs O) -> fails. Sonnet tests are half the price but measurably weaker detectors.
Needed n: paired SD of mutation diff ~0.2 -> to resolve a -3 pp margin ~150 unit-pairs (impractical); to confirm/refute the -17 pp effect vs O2 ~15-20 units with O2 reruns. Cheaper alternative worth testing: Sonnet Turn 1 + one "strengthen tests" Opus turn (mutation-driven), or Sonnet tests only for simple/static units (F3b, F1b, AU3, F2 had equal mutation scores).

## Spend and caveats
- Model spend: $17.94 (34 Turn-1 runs; limit $60). Mutation/scoring: no model cost.
- Caveats: one repo family (Next/jest, mostly UI), operator-regex mutants are crude, validity penalises interface differences, k=2, n=14 units, O2 on 6.
