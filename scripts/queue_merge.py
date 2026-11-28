"""Fold linear dependency links of an existing queue.yaml into fewer units (prepare_run.merge_chains), e.g. to shorten
a long chain before (re)starting a run. Units in `already_merged` and in --keep (e.g. ones already started) stay as
they are. A queue without `est_lines` merges any linear link (--same-files: only units sharing a file).

Usage: python queue_merge.py queue.yaml [--out merged.yaml] [--group 2] [--max-lines 600] [--same-files] [--keep U1,U2]
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prepare_run  # noqa: E402
import queue_run  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("queue")
    ap.add_argument("--out")
    ap.add_argument("--group", type=int, default=2, help="max original units per merged unit")
    ap.add_argument("--max-lines", type=int, default=600, help="budget for summed est_lines when present")
    ap.add_argument("--same-files", action="store_true")
    ap.add_argument("--keep", default="", help="comma-separated unit ids never merged")
    a = ap.parse_args(argv)
    if prepare_run.yaml is None:
        print("queue_merge: PyYAML is required", file=sys.stderr)
        return 2
    src = Path(a.queue)
    q = queue_run.load_queue(src)
    units = q.get("units") or []
    keep = tuple(x for x in a.keep.split(",") if x) + tuple(str(x) for x in q.get("already_merged") or [])
    had_est = any(isinstance(u.get("est_lines"), (int, float)) for u in units)
    work = units if had_est or a.same_files else [{**u, "est_lines": 0} for u in units]
    merged = prepare_run.merge_chains(work, a.max_lines, max_group=a.group, same_files=a.same_files, keep=keep)
    if not had_est:
        for u in merged:
            u.pop("est_lines", None)
    q["units"] = merged
    out = Path(a.out) if a.out else src.with_name(src.stem + ".merged" + src.suffix)
    out.write_text(prepare_run.dump_yaml(q), encoding="utf-8")
    print(f"queue_merge: {len(units)} -> {len(merged)} units -> {out}")
    for u in merged:
        print(f"  {u['id']}: deps={u.get('deps') or []}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
