# Handoff: powerpuff speed, 2026-11-29

## Measurements (91 unit logs: vetal 002/003/005, L2 9b)
| Stage | min/unit | share |
|---|---|---|
| plain-build session (median 22 min, ~52 tool calls, ~6 full `dotnet test` runs with timeout 280–540 s) | 33.6 | 37% |
| plain-tests session | 13.8 | 15% |
| gates after build | 10.7 | 12% |
| base check before tests | 5.7 | 6% |
| gates after tests (red on base) | 5.3 | 6% |
| fix rounds + their gates | ~10 | 11% |

| Run | units | wall, min | sum of units, min | effective parallelism | $ |
|---|---|---|---|---|---|
| vetal 005 | 12 | 605 | 1122 | 1.85 | 59 |
| vetal 003 | 26 | 1097 | 2220 | 2.0 | 113 |
| vetal 002 | 43 | 1856 | 2725 | 1.47 | 169 |
| L2 9b | 10 | 864 | 1146 | 1.33 | 49 |

One vetal check (U1): build 44 s + format 53 s + coverage (full `dotnet test` + cobertura) 162 s ≈ 4.5 min, ran 3–4 times per unit.

Conclusion: ~25 min/unit of fixed gate overhead + model sessions rerunning the whole suite. Unit count multiplies the fixed part; parallel 3 gives only 1.3–2×.

## Plan (by expected gain)
1. Build/fix prompts: run only affected tests (`--filter` on the unit's frozen test classes / `inner_loop`), full suite only via the driver's check. Expected: build session 22 → ~10 min.
2. Red-on-base: run only frozen acceptance tests, not the full gate set. Base check: reuse `verified_trees` across units of one run (same base commit).
3. Size budget: `--max-lines 800`; data/content files (YAML/MD under content/) counted separately or excluded.
4. prepare: merge consecutive units of one dependency chain touching the same files while within budget (target 006: 26 → ~13).
5. Parallelism: investigate why 3 slots give 1.3–2× (dependency chains vs host RAM vs devpool placement).

Done criteria: re-run timing script on the next run; per-unit wall ≤ 45 min, effective parallelism ≥ 2.5.
Timing script: `python scripts/unit_timing.py <run dir>...` (parses `HH:MM:SS` lines of `U*.log`, sums deltas by stage).

## Status 2026-11-29: plan items 1-4 shipped in 0.3.9 (becea3b), item 5 open
Baseline (0.3.8, `unit_timing.py` on vetal 005 + 003, 38 logs): build session 34.1, tests session 14.1, gates after build 12.9,
base check 5.3, red-on-base 5.1 min/unit; 005: 93.5 min/unit (1122/12), wall 605 min, parallelism 1.85; 003: 85.4 min/unit, wall 1097, parallelism 2.0.
006 (queue-006.yaml): 26 units, critical chain 11 links; `queue_merge.py --group 3 --keep U1,U4,U7` -> 20 units, chain 6 links.
Measure after 006 on 0.3.9: `python scripts/unit_timing.py <vetal>/.powerpuff/runs/2026-11-29-006-live-dialog` and compare
min/unit per stage, sum(units)/units, wall and wall/(sum/units) with the rows above. Done: <=45 min/unit, parallelism >=2.5.

Bench 2026-11-29 (laptop, vetal 005 U9 tree 3ea4de1, warm build; 2 frozen test classes, 45 tests):
| run | s |
|---|---|
| coverage gate `pp-coverage.py` (0.3.8 red-on-base / check) | 197 |
| inner loop `pp-coverage.py --inner` (0.3.8 session iteration) | 135 |
| focus `dotnet test --solution ... --filter-class x2` (0.3.9 session iteration + red-on-base) | 20 |
Expected per unit: build session ~6 iterations x (135-20) s = -11.5 min; red-on-base 5.1 -> ~0.5 min; base check 5.3 -> ~0
after merges. Full-run measurement: 006 on 0.3.9 (restarted 04:53 with the 20-unit merged queue).

## Interim measurement, 006 at 12:57 (17/20 units merged, from state.json)

| | 0.3.8 baseline (005 / 003) | 006 (0.3.9–0.3.12) |
|---|---|---|
| min/unit | 93.5 / 85.4 | **39.8** (−55%) |
| parallelism | 1.85 / 2.0 | 1.55 overall; 1.98 in the 0.3.10 window (05:45–10:31) |
| units | — | 26 → 20 after chain merging, critical chain 11 → 6 |
| $/unit | 59/? · 113/? | 40.2 for 17 units (2.4) |

Per-unit target ≤45 min: met. Parallelism ≥2.5: not met. It was dragged down by the laptop's claude login expiring at 11:44, so only one host ran from then on (fixed in 0.3.12), and by the chain tail U14-U15 → U16-18 → U19-21.
Final numbers: `unit_timing.py <run>` once summary.json exists.

## Final measurement, run 006 (QUEUE: done 17:04 after U19-U21 was fixed by hand and rerun; final tests-full green; merged into 003-wazzup-channel da2ca2f)

| | 0.3.8 baseline 005 / 003 | 006 (0.3.9–0.3.12) | change |
|---|---|---|---|
| min/unit | 93.5 / 85.4 | **41.9** (837 min / 20 units) | **−51…55%** |
| build session, min/unit | 34.1 | 16.0 | −53% |
| tests session | 14.1 | 8.6 | −39% |
| gates after build | 12.9 | 10.1 | −22% |
| base check | 5.3 | 4.9 | −8% |
| wall | 605 / 1097 min | 739 min, of which ~200 min units waited for a host | — |
| parallelism | 1.85 / 2.0 | 1.14 overall; ~1.56 without idle; 1.98 in 05:45–10:31 | not met |
| cost | $59 / $113 | $53.4 for 20 units | — |
| units / critical chain | — | 26 → 20 / 11 → 6 | — |

Done criteria: ≤45 min/unit **met**; parallelism ≥2.5 **not met**.

Why parallelism was not met:
- the laptop's claude login expired at 11:44 and was renewed only around 16:00, so one host ran meanwhile (0.3.12 now pauses on this instead of a retry loop);
- the PC had no RAM headroom (WSL, a game) and the queue waited 13:04–15:25;
- the 6-link chain tail.

Why U19-U21 failed: queue max_hours was 12 and the idle wait used it up, so forge got ~50 min.

Next steps:
- [ ] host-waiting time must not consume the queue budget;
- [ ] merge_chains must respect the size gate (U19-U21 also failed size);
- [ ] gates after build on the laptop are still 10 min/unit.

Hand fixes during the run: U4, U11, U19-U21 (one each). Idle according to the vetal session: ~1 h with no PC capacity, ~3 h U16-18 waiting for the laptop login, ~0.5 h plugin restarts.
