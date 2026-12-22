"""PreToolUse hook (driver sessions only): a session must not run the full test suite, the harness runs it once.

Active ONLY when env POWERPUFF_DRIVER=1 (forge_run / prepare_run set it for every `claude -p` they spawn); otherwise a
silent no-op. Denies (exit 2, stderr is shown to the model) a Bash command that contains a full test gate command of
the run (`.forge/full-test-commands.json`, written by forge_run; fallback: the `.forge/state.json` gates whose name
contains `test`) or a bare `dotnet test`, unless the same command line narrows the run (`--filter`, `--filter-class`,
`--filter-method`, `--filter-trait`, `--treenode-filter`, `-- --filter`, a `-k` expression, a `::` node id, a test file
path, `--testNamePattern`). The message points to `.forge/focus.txt` (the focused run the driver wrote).
"""

import json
import os
import re
import sys
from pathlib import Path

NARROW = re.compile(r"--filter(?:-class|-method|-trait|-namespace|-not\w*)?\b|--treenode-filter\b|\s-k\s|::|"
                    r"--testNamePattern\b|\s-t\s|\S\.(?:py|ts|tsx|js|jsx|cs)\b")
DOTNET_TEST = re.compile(r"\bdotnet\s+test\b")
SPLIT = re.compile(r"&&|\|\||;|\n|(?<!\|)\|(?!\|)")


def norm(s: str) -> str:
    return " ".join(s.split())


def find_forge(cwd: Path) -> Path | None:
    for d in (cwd, *cwd.parents):
        if (d / ".forge" / "state.json").is_file():
            return d / ".forge"
    return None


def full_commands(forge: Path) -> list[str]:
    try:
        raw = json.loads((forge / "full-test-commands.json").read_text(encoding="utf-8"))
        if isinstance(raw, list):
            return [norm(str(c)) for c in raw if str(c).strip()]
    except (OSError, ValueError):
        pass
    try:
        gates = json.loads((forge / "state.json").read_text(encoding="utf-8")).get("gates") or {}
    except (OSError, ValueError):
        return []
    return [norm(str(c)) for n, c in gates.items() if "test" in str(n).lower() and str(c).strip()]


def violation(command: str, full: list[str]) -> str | None:
    """The offending segment of a command line, or None. A segment is judged on its own (`a && b`)."""
    for seg in SPLIT.split(command):
        seg = norm(seg)
        if not seg:
            continue
        for c in full:  # the command itself may look like a file argument (`python run_tests.py`): judge the rest
            if c and c in seg and not NARROW.search(" " + seg.replace(c, " ", 1)):
                return seg
        if DOTNET_TEST.search(seg) and not NARROW.search(" " + seg):
            return seg
    return None


def main() -> int:
    if os.environ.get("POWERPUFF_DRIVER") != "1":
        return 0
    try:
        event = json.load(sys.stdin)
        command = str((event.get("tool_input") or {}).get("command") or "")
        cwd = Path(event.get("cwd") or os.getcwd())
    except (ValueError, AttributeError):
        return 0
    forge = find_forge(cwd)
    seg = violation(command, full_commands(forge) if forge else [])
    if not seg:
        return 0
    focus = ""
    if forge and (forge / "focus.txt").is_file():
        focus = (forge / "focus.txt").read_text(encoding="utf-8", errors="replace").strip()
    print(f"powerpuff: blocked `{seg[:200]}`: sessions must not run the full test suite; the harness runs it once per "
          "unit and sends any failure back. Run the focused tests instead"
          + (f": `{focus}`" if focus else " (narrow the command with a filter / test file)") + ".", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
