import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import forge_check  # noqa: E402
import prepare_run  # noqa: E402


def u(uid, deps=(), files=(), est=100, risk="low"):
    return {"id": uid, "title": uid, "deps": list(deps), "files": list(files), "est_lines": est, "risk": risk,
            "requirements": [f"FR-{uid}"], "spec": f"spec {uid}"}


def test_merge_linear_chain_in_pairs():
    units = [u("U1"), u("U2", ["U1"]), u("U3", ["U2"]), u("U4", ["U3"])]
    out = prepare_run.merge_chains(units, 250, max_group=2)
    assert [x["id"] for x in out] == ["U1-U2", "U3-U4"]
    assert out[1]["deps"] == ["U1-U2"]
    assert out[0]["requirements"] == ["FR-U1", "FR-U2"]
    assert "## Part U1" in out[0]["spec"] and "## Part U2" in out[0]["spec"]
    assert out[0]["est_lines"] == 200


def test_merge_respects_budget_and_fanout():
    units = [u("U1"), u("U2", ["U1"]), u("U3", ["U1"]), u("U4", ["U2"], est=500)]
    out = prepare_run.merge_chains(units, 400)
    assert sorted(x["id"] for x in out) == ["U1", "U2", "U3", "U4"]  # U1 fans out, U2+U4 over budget


def test_merge_requires_other_deps_upstream():
    units = [u("U1"), u("X"), u("U2", ["U1", "X"])]
    out = prepare_run.merge_chains(units, 1000)
    assert sorted(x["id"] for x in out) == ["U1", "U2", "X"]


def test_merge_keep_and_risk():
    units = [u("U1"), u("U2", ["U1"], risk="high"), u("U3", ["U2"]), u("U4", ["U3"])]
    out = prepare_run.merge_chains(units, 1000, max_group=2, keep=("U1",))
    assert [x["id"] for x in out] == ["U1", "U2-U3", "U4"]
    assert out[1]["risk"] == "high" and out[2]["deps"] == ["U2-U3"]


def test_focus_command_dotnet_xunit_v3(tmp_path):
    (tmp_path / "Directory.Packages.props").write_text('<PackageVersion Include="xunit.v3" Version="4" />')
    t = tmp_path / "tests" / "A.Tests"
    t.mkdir(parents=True)
    (t / "FooTests.cs").write_text("namespace A.Tests.Foo;\n\npublic sealed class FooTests\n{\n}\n")
    cmd = forge_check.focus_command("dotnet test --solution X.slnx", tmp_path, ["tests/A.Tests/FooTests.cs"])
    assert cmd == 'dotnet test --solution X.slnx --ignore-exit-code 8 --filter-class "A.Tests.Foo.FooTests"'


def test_focus_command_vstest_pytest_and_custom(tmp_path):
    (tmp_path / "T.cs").write_text("namespace N {\n  public class T { }\n}\n")
    assert forge_check.focus_command("dotnet test", tmp_path, ["T.cs"]) == 'dotnet test --filter "FullyQualifiedName~N.T"'
    assert forge_check.focus_command("python -m pytest -q", tmp_path, ["tests/test_a.py"]) == \
        'python -m pytest -q "tests/test_a.py"'
    assert forge_check.focus_command("python scripts/cov.py", tmp_path, ["tests/test_a.py"]) is None
    assert forge_check.focus_command("run {test_classes}", tmp_path, ["T.cs"]) == "run N.T"
    assert forge_check.focus_command("dotnet test --filter X", tmp_path, ["T.cs"]) is None


def _git(cwd, *args):
    import subprocess
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=cwd, check=True,
                          capture_output=True, text=True).stdout.strip()


def test_back_to_back_merges_of_verified_trees_are_verified(tmp_path):
    import threading
    import queue_run
    r = tmp_path / "r"
    r.mkdir()
    _git(r, "init", "-q", "-b", "main")
    (r / "a.txt").write_text("0")
    _git(r, "add", "-A")
    _git(r, "commit", "-qm", "base")
    trees = [_git(r, "rev-parse", "HEAD^{tree}")]
    names = ("u1", "u2", "u3")
    for name in names:  # every unit starts from the same base, then they land back to back
        _git(r, "checkout", "-qb", name, "main")
        (r / f"{name}.txt").write_text(name)
        _git(r, "add", "-A")
        _git(r, "commit", "-qm", name)
        trees.append(_git(r, "rev-parse", "HEAD^{tree}"))
        _git(r, "checkout", "-q", "main")
    for name in names:
        _git(r, "merge", "--no-ff", "-qm", f"powerpuff: merge {name} (x)", name)
    mid = _git(r, "rev-parse", "HEAD~1^{tree}")
    assert mid not in trees and _git(r, "rev-parse", "HEAD^{tree}") not in trees
    q = queue_run.Queue.__new__(queue_run.Queue)
    q.st, q.cfg, q.lock = {"verified_trees": list(trees)}, {}, threading.Lock()
    assert q.merge_verified(r, "HEAD", set(trees), 30)
    assert mid in q.st["verified_trees"] and _git(r, "rev-parse", "HEAD^{tree}") in q.st["verified_trees"]
    q.st["verified_trees"] = trees[:3]
    assert not q.merge_verified(r, "HEAD", set(trees[:3]), 30)


def test_expired_login_is_recognised():
    import forge_run
    msg = ("Failed to authenticate: this login reached its time limit and cannot be renewed. Run `claude auth login` "
           "to sign in again")
    assert forge_run.AUTH_FAIL.search(msg)
    assert not forge_run.AUTH_FAIL.search("API Error: 529 overloaded")
