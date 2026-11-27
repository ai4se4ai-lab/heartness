"""Re-derive the paper's evaluation results from the shipped raw records and compare.

Runs on a CPU in a few minutes, without a GPU, model server or network:

  1. re-processes the synthetic campaign (S2) and the public replay (S3) metadata,
  2. re-processes the three live slices (S1) from their records, oracle labels and LLM caches,
  3. regenerates every number in the paper (scripts/paper_macros.py) into a scratch copy of
     results/processed/paper_macros.tex, the macro block the manuscript was typeset with,

then compares everything with the shipped files and with that macro block.
Shipped files are restored afterwards, so the check leaves the package unchanged
(pass --keep to keep the regenerated files instead).

    PYTHONPATH=src python check_results.py        # or: make check
"""
from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
PAPER = HERE / "results" / "processed" / "paper_macros.tex"  # the paper's generated number block
SLICES = ("live-fir", "live-fir-curate", "live-fir-late")
# Wall-clock measurements differ between machines; everything else must match exactly.
VOLATILE = re.compile(r"(second|time|timing|elapsed|duration|_s$|^s$|_ms$|^host|python|platform|"
                      r"^date|created_at|machine|^cpu|memory|percent)", re.I)


def run(*args: str) -> None:
    env = dict(os.environ, PYTHONPATH=f"{HERE / 'src'}{os.pathsep}{HERE}")
    print("  $", " ".join(args), flush=True)
    subprocess.run([sys.executable, *args], cwd=HERE, env=env, check=True,
                   stdout=subprocess.DEVNULL)


def same(a: Any, b: Any, path: str, out: list[str]) -> None:
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if VOLATILE.search(str(k)):
                continue
            if k not in a or k not in b:
                out.append(f"{path}/{k}: present in only one version")
            else:
                same(a[k], b[k], f"{path}/{k}", out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{path}: length {len(a)} != {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            same(x, y, f"{path}[{i}]", out)
    elif isinstance(a, float) or isinstance(b, float):
        try:
            if not math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=1e-12):
                out.append(f"{path}: {a} != {b}")
        except (TypeError, ValueError):
            out.append(f"{path}: {a!r} != {b!r}")
    elif a != b:
        out.append(f"{path}: {a!r} != {b!r}")


def compare(old: Path, new: Path) -> list[str]:
    out: list[str] = []
    for f in sorted(old.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(old)
        g = new / rel
        if not g.exists():
            out.append(f"{rel}: not regenerated")
        elif f.suffix == ".json":
            same(json.loads(f.read_text()), json.loads(g.read_text()), str(rel), out)
        elif f.suffix == ".csv":
            a, b = f.read_text().splitlines(), g.read_text().splitlines()
            head = a[0].split(",") if a else []
            keep = [i for i, h in enumerate(head) if not VOLATILE.search(h)]
            def rows(lines: list[str]) -> list[list[str]]:
                return [[r.split(",")[i] for i in keep if i < len(r.split(","))] for r in lines]
            if rows(a) != rows(b):
                out.append(f"{rel}: CSV content differs")
    return out


def macro_block(text: str) -> dict[str, str]:
    block = text[text.index("%% BEGIN GENERATED MACROS"):text.index("%% END GENERATED MACROS")]
    return dict(re.findall(r"\\newcommand\{\\(\w+)\}\{(.*)\}$", block, re.M))


def main() -> int:
    keep = "--keep" in sys.argv
    tmp = Path(tempfile.mkdtemp(prefix="heartness-check-"))
    shipped = tmp / "processed"
    shutil.copytree(HERE / "results" / "processed", shipped)
    shutil.copytree(HERE / "results" / "figures", tmp / "figures")  # re-plotted PDFs carry dates
    index = (HERE / "experiments" / "EXPERIMENT_INDEX.md").read_text()
    failures: list[str] = []
    try:
        print("1/3 synthetic campaign (S2) and public replay metadata (S3)")
        run("-m", "experiments.process")
        print("2/3 live slices (S1): records + oracle labels + LLM caches, no model server")
        for name in SLICES:
            run("-m", "experiments.live.process", "report", f"results/raw/{name}")
        print("3/3 paper numbers")
        scratch = tmp / "paper_macros.tex"
        shutil.copy(PAPER, scratch)
        run("-c", "import sys; sys.path.insert(0, 'scripts'); from pathlib import Path; "
                  f"import paper_macros as m; m.PAPER = Path({str(scratch)!r}); m.main()")
        failures += compare(shipped, HERE / "results" / "processed")
        paper, regenerated = macro_block(PAPER.read_text()), macro_block(scratch.read_text())
        differ = sorted(k for k in paper.keys() | regenerated.keys()
                        if paper.get(k) != regenerated.get(k) and not VOLATILE.search(k))
        timing = sum(1 for k in paper.keys() | regenerated.keys()
                     if paper.get(k) != regenerated.get(k) and VOLATILE.search(k))
        failures += [f"macro \\{k}: paper {paper.get(k)!r} != regenerated {regenerated.get(k)!r}"
                     for k in differ]
        print(f"\nPaper macros: {len(paper)} in the paper, {len(regenerated)} regenerated, "
              f"{len(paper) - len(differ) - timing} identical, {timing} timing-dependent "
              f"(machine-specific, not compared), {len(differ)} different.")
    finally:
        if not keep:
            shutil.rmtree(HERE / "results" / "processed")
            shutil.copytree(shipped, HERE / "results" / "processed")
            shutil.rmtree(HERE / "results" / "figures")
            shutil.copytree(tmp / "figures", HERE / "results" / "figures")
            (HERE / "experiments" / "EXPERIMENT_INDEX.md").write_text(index)
        shutil.rmtree(tmp, ignore_errors=True)
    if failures:
        print(f"\nMISMATCHES ({len(failures)}):")
        print("\n".join("  " + f for f in failures[:200]))
        return 1
    print("OK: every processed result and every non-timing number in the paper was reproduced "
          "from the shipped raw records.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
