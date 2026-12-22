"""0.4.0: session isolation + tool whitelist, full tests once per unit, hook_bash, soft gates, parallel slicing."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "scripts"))
import forge_run  # noqa: E402
import hook_bash  # noqa: E402
import prepare_run  # noqa: E402
import queue_run  # noqa: E402
from test_forge_profile import profile  # noqa: E402
from test_forge_run import BAD, FINAL  # noqa: E402
from test_hooks import run as run_hook  # noqa: E402
from test_plain_engine import PH  # noqa: E402
from test_prepare_run import GOOD, Harness as PrepH, U1, unit, units_text  # noqa: E402

BASH = ROOT / "scripts" / "hook_bash.py"
LINT = "import sys, app\nsys.exit(0 if app.foo() == 42 else 1)\n"
FOCUS = ("import sys, app\nopen('.forge/focus.marker', 'a').write('x')\nsys.exit(0 if app.foo() == 42 else 1)\n")
FULL = "open('.forge/full.marker', 'a').write('x')\n"


def progress(h: PH) -> str:
    return (h.repo / ".forge" / "progress.md").read_text(encoding="utf-8")


def two_phase(tmp: Path, extra: str = "") -> PH:
    h = PH(tmp, profile(gates="  iteration: [lint, unit]\n", commands={"lint": "python lint.py", "unit": "python full.py"},
                        extra="test_gates: [unit]\nfocus_loop: python focus.py {tests}\n" + extra))
    for name, body in (("lint.py", LINT), ("focus.py", FOCUS), ("full.py", FULL)):
        (h.repo / name).write_text(body, encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=h.repo, check=True, capture_output=True)
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--no-gpg-sign", "-m", "gates"],
                   cwd=h.repo, check=True, capture_output=True)
    return h


# ---- 1. isolation ------------------------------------------------------------------------------------
def test_sessions_are_isolated_by_default(tmp_path: Path) -> None:
    h = PH(tmp_path)
    assert h.run().rc == 0
    for c in h.calls():
        a = c["argv"]
        assert a[a.index("--setting-sources") + 1] == "project,local"
        assert Path(a[a.index("--plugin-dir") + 1]) == ROOT
        assert a[a.index("--tools") + 1] == "Bash,Read,Edit,Write,Grep,Glob"
        assert c["bash_timeouts"] == ["600000", "1800000"]


def test_isolation_opt_out_by_profile_and_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "a").mkdir()
    h = PH(tmp_path / "a", profile(extra="test_gates: [unit]\nisolate: false\n"))
    assert h.run().rc == 0
    assert all(not {"--setting-sources", "--plugin-dir", "--tools"} & set(c["argv"]) for c in h.calls())
    (tmp_path / "b").mkdir()
    monkeypatch.setenv("POWERPUFF_ISOLATE", "0")
    g = PH(tmp_path / "b")
    assert g.run().rc == 0
    assert all("--setting-sources" not in c["argv"] for c in g.calls())


def test_tools_key_overrides_the_whitelist(tmp_path: Path) -> None:
    (tmp_path / "a").mkdir()
    h = PH(tmp_path / "a", profile(extra="test_gates: [unit]\ntools: [Bash, Read]\n"))
    assert h.run().rc == 0
    assert {c["argv"][c["argv"].index("--tools") + 1] for c in h.calls()} == {"Bash,Read"}
    (tmp_path / "b").mkdir()
    g = PH(tmp_path / "b", profile(extra="test_gates: [unit]\ntools: all\n"))
    assert g.run().rc == 0
    assert all("--tools" not in c["argv"] and "--setting-sources" in c["argv"] for c in g.calls())


def test_session_flags_helper(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("POWERPUFF_ISOLATE", raising=False)
    assert forge_run.session_flags({"isolate": "false"}) == []
    assert forge_run.session_flags(None, "Read,Grep,Glob")[-1] == "Read,Grep,Glob"
    monkeypatch.setenv("BASH_DEFAULT_TIMEOUT_MS", "5")
    monkeypatch.delenv("BASH_MAX_TIMEOUT_MS", raising=False)
    assert forge_run.session_env(dict(os.environ))["BASH_DEFAULT_TIMEOUT_MS"] == "5"
    assert forge_run.session_env({})["BASH_MAX_TIMEOUT_MS"] == "1800000"
    assert forge_run.session_env({})["POWERPUFF_DRIVER"] == "1"


def test_prepare_sessions_are_isolated_and_read_only(tmp_path: Path) -> None:
    h = PrepH(tmp_path)
    r = h.run(None, "--assume-defaults")
    assert r.rc == 0, r.out + r.err
    for c in h.calls():
        a = c["argv"]
        assert a[a.index("--tools") + 1] == "Read,Grep,Glob" and "--plugin-dir" in a and "--setting-sources" in a


# ---- 3. full tests once per unit -----------------------------------------------------------------------
def test_full_tests_wait_for_a_green_phase_one(tmp_path: Path) -> None:
    h = two_phase(tmp_path)
    h.scenario({"pbuild": [{"base": True, "write": BAD}], "fix": ["default"]})
    r = h.run()
    assert r.rc == 0, r.err + progress(h)
    assert (h.repo / ".forge" / "full.marker").read_text(encoding="utf-8") == "x"  # once, after the fix round
    fix = h.of("fix")[0]["prompt"]
    assert "skipped: phase 1 red" not in fix and '"lint"' in fix and '"focus"' in fix
    assert "gates={'lint': False, 'focus': False, 'unit': False}" in progress(h)


def test_every_check_keeps_the_old_behaviour(tmp_path: Path) -> None:
    h = two_phase(tmp_path, "full_tests: every_check\n")
    h.scenario({"pbuild": [{"base": True, "write": BAD}], "fix": ["default"]})
    assert h.run().rc == 0
    assert (h.repo / ".forge" / "full.marker").read_text(encoding="utf-8") == "xx"
    assert "focus" not in progress(h).split("check: done")[1]


def test_phase_one_red_skips_the_full_gates_in_the_report(tmp_path: Path) -> None:
    h = two_phase(tmp_path)
    h.scenario({"pbuild": [{"base": True, "write": BAD}], "fix": [{"base": True, "write": BAD, "append": {"n.txt": "x"}}]})
    r = h.run("Build foo", "--max-fix-rounds", "1")
    assert r.rc == 1 and FINAL(r.out) == "FORGE: failed"
    unit_res = json.loads((h.repo / ".forge" / "check.json").read_text(encoding="utf-8"))["gates"]["results"]["unit"]
    assert unit_res["ok"] is False and unit_res["tail"] == "skipped: phase 1 red"
    assert not (h.repo / ".forge" / "full.marker").exists()


# ---- 4. hook_bash --------------------------------------------------------------------------------------
@pytest.fixture
def forge_dir(tmp_path: Path) -> Path:
    f = tmp_path / ".forge"
    f.mkdir()
    (f / "state.json").write_text(json.dumps({"gates": {"lint": "ruff check .", "tests": "pytest  -q"}}), encoding="utf-8")
    return tmp_path


def bash(cwd: Path, command: str, **env: str):
    return run_hook(BASH, {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": command}},
                    cwd, **env)


def test_hook_bash_is_inert_outside_the_driver(forge_dir: Path) -> None:
    assert bash(forge_dir, "dotnet test X.sln").returncode == 0


def test_hook_bash_denies_full_runs_and_points_to_the_focus(forge_dir: Path) -> None:
    (forge_dir / ".forge" / "focus.txt").write_text("pytest -q tests/test_a.py\n", encoding="utf-8")
    for cmd in ("pytest -q", "cd x && pytest   -q | tail -5", "dotnet test X.sln", "dotnet test X.sln -c Release"):
        r = bash(forge_dir, cmd, POWERPUFF_DRIVER="1")
        assert r.returncode == 2, cmd
        assert "pytest -q tests/test_a.py" in r.stderr and "full test suite" in r.stderr


def test_hook_bash_allows_narrowed_and_other_commands(forge_dir: Path) -> None:
    for cmd in ("ruff check .", "pytest -q tests/test_a.py", 'dotnet test X.sln --filter "FullyQualifiedName~A"',
                "dotnet test X.sln --filter-class A.B", "dotnet test X.sln -- --filter-method Foo", "git status",
                "dotnet test X.sln --treenode-filter /*/*/A/*"):
        assert bash(forge_dir, cmd, POWERPUFF_DRIVER="1").returncode == 0, cmd


def test_hook_bash_prefers_the_driver_command_list(forge_dir: Path) -> None:
    (forge_dir / ".forge" / "full-test-commands.json").write_text(json.dumps(["npm run check"]), encoding="utf-8")
    assert bash(forge_dir, "npm run check", POWERPUFF_DRIVER="1").returncode == 2
    assert bash(forge_dir, "pytest -q", POWERPUFF_DRIVER="1").returncode == 0


def test_driver_writes_the_guard_files(tmp_path: Path) -> None:
    h = two_phase(tmp_path)
    assert h.run().rc == 0
    forge = h.repo / ".forge"
    assert json.loads((forge / "full-test-commands.json").read_text(encoding="utf-8")) == ["python full.py"]
    assert hook_bash.violation("python full.py", ["python full.py"]) == "python full.py"
    assert "focus.py" in (forge / "focus.txt").read_text(encoding="utf-8")


# ---- 5. soft gates -------------------------------------------------------------------------------------
def soft_harness(tmp: Path, extra: str = "") -> PH:
    from fake_claude import GATE
    return PH(tmp, profile(gates="  iteration: [unit, duplication]\n",
                           commands={"unit": GATE, "duplication": 'python -c "import sys; sys.exit(1)"'},
                           extra="test_gates: [unit]\n" + extra))


def test_soft_gate_red_is_waived_after_one_round(tmp_path: Path) -> None:
    h = soft_harness(tmp_path)
    r = h.run()
    assert r.rc == 0, r.err + progress(h)
    assert FINAL(r.out) == "FORGE: done"
    assert h.stages() == ["ptests", "pbuild", "fix"]  # one soft round, no opus escalation, no stuck
    assert h.state()["waived_gates"] == ["duplication"] and h.state()["build_green"] is True
    assert "plain-build: waived soft gates ['duplication'] (recorded for audit)" in progress(h)
    assert "## Waived gates\n- duplication" in h.report()


def test_hard_gate_still_gets_the_old_stuck_behaviour(tmp_path: Path) -> None:
    h = soft_harness(tmp_path, "soft_gates: []\n")
    r = h.run()
    assert r.rc == 1 and FINAL(r.out) == "FORGE: failed" and "stuck: fix round 1 changed nothing" in h.report()
    assert "waived_gates" not in h.state()


def test_queue_surfaces_waived_gates(tmp_path: Path) -> None:
    from test_queue_run import QH, unit as qunit
    h = QH(tmp_path)
    q = h.queue([qunit("U1")])
    assert h.run(q).rc == 0
    snap = h.run_dir / "forge" / "U1" / "state.json"
    state = json.loads(snap.read_text(encoding="utf-8"))
    state["waived_gates"] = ["size", "duplication"]
    snap.write_text(json.dumps(state), encoding="utf-8")
    h.run(q)
    assert h.summary()["waived"] == [{"id": "U1", "gates": ["size", "duplication"]}]
    text = (h.run_dir / "SUMMARY.md").read_text(encoding="utf-8")
    assert "## Waived gates\n- U1: size, duplication" in text


# ---- 6/7. prepare --------------------------------------------------------------------------------------
def test_prepare_writes_auto_merge_low_and_high(tmp_path: Path) -> None:
    h = PrepH(tmp_path)
    assert h.run(None, "--assume-defaults").rc == 0
    assert queue_run.load_queue(h.out)["auto_merge"] == ["low", "high"]


def test_critical_path_and_threshold() -> None:
    chain = [unit(f"U{i}", [f"U{i - 1}"] if i else [], ["FR-1"], [f"src/{i}.py"]) for i in range(5)]
    assert prepare_run.critical_path(chain) == ["U0", "U1", "U2", "U3", "U4"]
    assert prepare_run.too_long(chain) and not prepare_run.too_long(chain[:3])
    wide = [unit(f"W{i}", [], ["FR-1"], [f"src/w{i}.py"]) for i in range(6)]
    assert len(prepare_run.critical_path(wide)) == 1 and not prepare_run.too_long(wide)


def test_long_chain_gets_one_reslice_round(tmp_path: Path) -> None:
    files = lambda i: [f"src/f{i}.py"]  # noqa: E731
    chain = [unit("U1", [], ["FR-001", "AS-1"], files(1), est=500)] + [
        unit(f"U{i}", [f"U{i - 1}"], ["FR-002", "AS-2"] if i == 2 else [], files(i), est=500) for i in range(2, 6)]
    wide = [unit("U1", [], ["FR-001", "AS-1"], files(1), est=500), unit("U2", [], ["FR-002", "AS-2"], files(2), est=500),
            unit("U3", [], [], files(3), est=500), unit("U4", [], [], files(4), est=500),
            unit("U5", ["U1", "U2", "U3", "U4"], [], files(5), est=500)]
    h = PrepH(tmp_path)
    h.scenario(slice=[{"text": units_text(*chain)}, {"text": units_text(*wide)}])
    r = h.run(None, "--assume-defaults", "--no-merge-chains")
    assert r.rc == 0, r.out + r.err
    assert [c["stage"] for c in h.calls()].count("slice") == 2
    assert "U1 -> U2 -> U3 -> U4 -> U5" in h.calls()[-1]["prompt"] and "LENGTH" not in h.calls()[-1]["prompt"]
    assert "slice: critical path 5 (U1, U2, U3, U4, U5)" in r.out
    assert "slice: re-sliced, critical path 2 (U1, U5)" in r.out
    assert len(queue_run.load_queue(h.out)["units"]) == 5 and queue_run.load_queue(h.out)["units"][-1]["deps"]
    assert prepare_run.critical_path(wide) == ["U1", "U5"]


def test_reslice_keeps_the_shorter_graph_only(tmp_path: Path) -> None:
    chain = [unit("U1", [], ["FR-001", "AS-1"], ["src/f1.py"]), unit("U2", ["U1"], ["FR-002", "AS-2"], ["src/f2.py"]),
             unit("U3", ["U2"], [], ["src/f3.py"]), unit("U4", ["U3"], [], ["src/f4.py"])]
    h = PrepH(tmp_path)
    h.scenario(slice=[{"text": units_text(*chain)}, {"text": units_text(*chain)}])
    assert h.run(None, "--assume-defaults", "--no-merge-chains").rc == 0
    assert [c["stage"] for c in h.calls()].count("slice") == 2
