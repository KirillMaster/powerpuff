# Changelog

## 0.4.0
Fewer human stops, faster slices (measured on 33 `claude -p` sessions of a real l2 run, 2026-12-22).
- Session isolation: every `claude -p` of forge_run / prepare_run gets `--setting-sources project,local` and `--plugin-dir <plugin root>` (user-level hooks, skills, CLAUDE.md and plugins are not loaded; the plugin's own hooks are) plus a tool whitelist `--tools Bash,Read,Edit,Write,Grep,Glob` (prepare: `Read,Grep,Glob`; ~11K instead of ~41K tokens of tool schemas per request). Child env gets `BASH_DEFAULT_TIMEOUT_MS=600000` / `BASH_MAX_TIMEOUT_MS=1800000` unless set, so focused builds run in the foreground. Opt out: profile `isolate: false` or `POWERPUFF_ISOLATE=0`; profile `tools` (list / `all`) overrides the whitelist.
- Advisor only for escalation by default: profile `advisor_stages` (build, fix, escalation; default `[escalation]`). `advisor` / `--advisor` / `POWERPUFF_ADVISOR` still select the model; the "configured but never called" warning needs an eligible session.
- Full test suite once per unit: with a focused run available the check runs phase 1 (all gates except the test gates + the focused run as gate `focus`) and the full test gates only when phase 1 is green (red soft gates do not hold them back); a red phase 1 reports them as skipped. Profile `full_tests: unit` (default) | `every_check`.
- New PreToolUse hook `scripts/hook_bash.py` (active only with `POWERPUFF_DRIVER=1`): a session cannot run a full test gate command or a bare `dotnet test`; the message points to `.forge/focus.txt`. forge_run writes `.forge/full-test-commands.json` and `.forge/focus.txt`.
- Soft gates: profile `soft_gates` (default duplication, size, complexity). Red only on them: one fix round, then the gates are waived (`waived_gates` in the forge state/result, `## Waived gates` in REPORT.md) - no opus escalation, no "stuck". queue_run shows `waived: ...` in the unit reason and a "Waived gates" section in SUMMARY.md. Hard gates keep the old stuck behaviour.
- prepare writes `auto_merge: [low, high]` (the integration branch is audited as a whole), so high-risk units no longer block their dependents. Existing queue files are unchanged.
- prepare slicing: rules for parallel slices and a single wiring unit for hub files; after slicing the critical path is logged and, if longer than max(3, ceil(n/3)), ONE re-slice round runs with the chain as feedback; the shorter graph wins.

## 0.3.12
- forge/queue: an expired claude login ("Failed to authenticate ... claude auth login") pauses with FORGE: paused (claude login expired) and stops the unit instead of retrying it as API unreachable

## 0.3.11
- queue base check: `base_check: merge` proves merges recursively - integration tips that landed back to back with no unit started in between (U12 then U2b in vetal 006) were never base-checked themselves, so the next unit (U3) ran a full 9.5-min base check on 0.3.10.

## 0.3.10
- queue rate slots: `allowed_warning` no longer forces 1 slot by itself; the window `utilization` decides (>=90 % -> 1, >=75 % -> N/2), a warning without a load figure halves the slots. A seven-day warning at 64 % held vetal 006 on 0.3.9 to one unit at a time for days.

## 0.3.9
Speed fixes from the 2026-11-29 timing of 91 unit logs (vetal 002/003/005, L2 9b: ~25 min/unit of fixed gate overhead, build sessions re-running the whole suite ~6 times, 006 a chain of 11 units x 50-70 min).
- forge_run: focused test loop - the inner loop narrowed to the unit's frozen acceptance tests (profile `focus_loop`, `{tests}` / `{test_classes}`; default derived from the inner loop / test gates / `commands.tests`: `dotnet test` gets `--filter-class` on xUnit v3 MTP or `--filter FullyQualifiedName~`, pytest/vitest/jest get the files). Build/fix sessions iterate on it, run the inner loop once at the end, never the whole suite.
- forge_run: red-on-base runs the focused frozen tests only; a green or inconclusive focused run falls back to the test gates (a filter that matched nothing never passes as "vacuous").
- queue_run: `base_check: merge` (default) - a base that is a clean powerpuff merge of verified trees is not checked again; `strict` restores the old rule.
- diff_gates size: default `--max-lines 800` (presets too); YAML/MD/JSON under `content/` reported as `data_lines`, not budgeted (`--data GLOB`, `--count-data`).
- prepare: `--max-unit-lines` default 600 (was 200); linear dependency links within the budget are folded into one unit (`merge_chains`, max 3 originals; `--no-merge-chains` opts out). `scripts/queue_merge.py` folds an existing queue.yaml (`--group 2`, `--keep`).
- `scripts/unit_timing.py <run dir>...`: per-stage minutes per unit from `U*.log`.

## 0.3.8
- plain build/fix sessions default to `sonnet` when the main model is opus/fable (profile `model_build: opus` opts out); `model_tests` / `--model-tests` pick the model of the test turns.
- Prompt cache: `cache_ttl` (profile) / `POWERPUFF_CACHE_TTL` env; default 5m (`FORCE_PROMPT_CACHING_5M`), `1h` opts into the long cache.
- Prompts carry a batching rule: independent tool calls in one message, each file read once.
- queue: `parallel` defaults to 3 (env `POWERPUFF_PARALLEL` changes it; queue key and `--parallel` win). Deps, shared files and the rate throttle still gate the slots.
- Driver-side formatting: after every plain build/fix session the driver runs `format_fix` itself and commits the result; `dotnet format` is scoped with `--include <files changed by the unit>` (skipped when no source file changed), the same scoping applies to `dotnet format --verify-no-changes` gates. The prompts no longer tell the model to run the formatter.
- Warm worktree pool: finished/failed unit worktrees stay where they are and are registered in `<repo>/.powerpuff/pool/pool.json` (max 6); the next unit runs in such a tree IN PLACE (never `git worktree move`: MSBuild caches hold absolute paths, a moved tree recompiled from scratch in a measurement) and is reused (branch reset to the integration tip, everything but `bin/ obj/ node_modules/ .venv/ TestResults/` cleaned, so builds are incremental). Opt out: `worktree_pool: off` (queue/profile) or `POWERPUFF_POOL=0`. The integration worktree is not pooled.

## 0.3.7
- advisor: user-level default `POWERPUFF_ADVISOR` (env) for forge_run build/fix and prepare_run sessions; order: `--advisor` / queue `advisor` > profile `advisor` (`off` disables) > env. Enables the advisor in repos whose tracked `powerpuff.yaml` should not change.

## 0.3.6
- Claude Code advisor: profile/queue key `advisor` and `--advisor` (forge_run, prepare_run) turn on a stronger advisor model (e.g. `fable`) in plain build/fix sessions and in prepare sessions, via `claude -p --settings` `advisorModel`. Intended pairing: `model_build: sonnet` + `advisor: fable`. Advisor calls are counted (`state.json` `advisor`, `advisor_calls=` in progress); an unavailable advisor or one never called (missing Fable usage-credit consent) is a WARNING, the run continues. prepare_run writes `advisor` into the emitted queue. Advisor tokens are uncached input of the advisor model and count against `max_usd` through `total_cost_usd`.

## 0.3.5
- forge_check: frozen tests are compared ignoring line endings (LF/CRLF): a worktree on a host with core.autocrlf=true restored a tampered frozen test as CRLF, its sha never matched and every check failed - false "stuck" on a valid tree (vetal U15/U27).
- forge_run: a check that restored a tampered frozen test is not cached, the restored tree is checked afresh next time.

## 0.3.4
- forge_run: the inner loop is ON by default - without an `inner_loop` key in the profile the build/fix sessions iterate on the test gates only (`test_gates`, or gates named *test*) and the driver runs the full gate set. `inner_loop: off` restores the old behaviour (the session runs every gate). Profiles without test gates keep the plain gate list.

## 0.3.3
Speed fixes from the 2026-11-26 vetal_project audit (sessions waited 72% of their time on their own full-coverage runs: 113 runs x 4.4 min; A/B on unit U13: 53.6 -> 15.6 min, same gates and test count).
- forge_run: profile key `inner_loop` - a fast targeted check the build/fix sessions iterate on; the full gates are run only by the driver's check (before: the prompt told the model to run every gate until green, then check re-ran them).
- queue_run: `base is red` no longer spends an attempt: the unit waits for a new integration tip (up to 15 min, 3 times) and starts again from a fresh worktree.

## 0.3.2
Speed and cost fixes from the 2026-11-23/24 queue runs (6 runs, 179 sessions, $178 notional, 1 809 unit-minutes: sessions 50%, gate checks 30%, red-on-base 9%).
- forge_run: the same tree is never checked twice in one process. A fix round that changed nothing and `finish` right after a check reuse the last `forge_check` result instead of re-running every gate (57 duplicate checks, 172 min in those runs).
- plain engine: a fix round that changes nothing first gets one escalation round in a fresh session with the main model, the gate output and the disputes; only a second no-change round ends as `stuck` (41 stuck rounds in those runs, each waiting for a human).
- plain engine: turn 1 runs the test gates itself and must see every new acceptance test fail before it finishes (36 vacuous suites cost an extra session and an extra test run each).
- queue_run: `SUMMARY.md` / `summary.json` count the cost of failed earlier attempts (archived by a retry) per unit and per model; before, only the last attempt was counted (one run showed $51 instead of $90).
- Gates run with UTF-8 stdio (`PYTHONUTF8=1`) so Python tools do not crash on a cp1252 console; profile `setup` / `format_fix` steps of a monorepo `cd` from `{root}` instead of the previous step's directory.

## 0.3.1
English translation of docs, prompts and messages.

## 0.3.0
Cost/speed refactor after a 12-hour overnight run (64 units, 81 runs, ~$544 notional; see docs/HANDOFF-2026-11-22-cost-refactor.md).
- Unit prompts carry a slice of the shared spec (`scripts/spec_slice.py`) instead of the whole spec: yamlkit items named by the unit's `requirements`/text, their tasks, contracts and entities; markdown paragraphs with those ids; paths for the rest. 211K -> ~14K characters per unit on the reference project; the coverage check now asks only for the unit's own ids.
- Rate limits: a `rate_limit_event` with `status: rejected` (the CLI's "You've hit your 5-hour limit") is a rate limit, not an API outage: the run waits for `resetsAt` and continues the same stage instead of `FORGE: paused` and a restart from scratch. Sessions write the account's rate state to `POWERPUFF_RATE_FILE`.
- plain engine: the build turn is a fresh session (`--model-build` / profile `model_build`); fix rounds continue it, or start a fresh session with a short handoff when `--model-fix` / `model_fix` differs; the last fix round escalates to `--model`.
- A fix round that changes nothing ends as `FORGE: failed (stuck: ...)`, resumable at `plain-build`; the queue reports it as `needs-answer` with the start of `.forge/disputes.md`, no retry.
- queue_run: `--parallel N` / `parallel` (independent units at once in one integration branch; slots shrink at >=75%/90% of the 5-hour window and stop on a rejected window), `max_attempts` (default 2; the retry starts from a fresh branch with the previous reason and disputes), `already_merged`, `budget.unit_usd`, `model_build` / `model_fix`.
- queue_run: a tree whose gates were green once (base of a unit or the result of a done unit) skips the base check of later units (`--skip-base-check` still runs `setup`).
- Headless sessions run with `--strict-mcp-config` (no user MCP servers).

## 0.2.0
- `forge_run.py --engine plain` (default): one Opus session (questions + frozen acceptance tests, then the code via `--resume`), gates from the profile run by the script, fix rounds in the same session (`--max-fix-rounds`, 4); `--accept` opt-in. See `docs/engine-plain.md`.
- No `powerpuff.yaml`: gates drafted from the stack presets into `.forge/powerpuff.draft.yaml` (not approved); gates red on the untouched base are excluded from a draft and listed in the report, an approved profile keeps a red base fatal.
- Fix rounds stop when a round leaves the tree unchanged.
- Profile `setup` (dependency install) runs once before the base check; presets fill it for TypeScript, Python (requirements.txt) and .NET. A draft gate whose tool is missing is excluded like a red-on-base gate.
- Spec `R<n>` ids and yamlkit ids (`AS-n`, `AC-n`, `FR-n`) not named by any acceptance test get one cover turn before the freeze; the rest is reported as `uncovered`.
- `diff_gates duplication` ignores clones inside frozen acceptance tests (still catches copies from them into code).
- Fix: resumed sessions were costed with the session's cumulative `total_cost_usd`; only the increment is counted now.

## 0.1.0
- Initial import from bob-pipeline 1.15.0: `scripts/forge_run.py` (script orchestrator), `scripts/forge_check.py` (deterministic done-check), `/forge` command, design and research docs.
