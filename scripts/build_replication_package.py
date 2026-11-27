"""Assemble the reviewer replication package in docs/replication-package/.

The package mirrors the repository layout, so every command in the package README runs
unchanged inside it. It contains the code, the tests, the paper's generated numbers, every processed result and
the raw campaigns and LLM caches the paper's numbers are derived from. Internal working
material (project log, automated review rounds, prompts, HPC job logs, smoke runs and
superseded campaigns) is left out.

    .venv/bin/python scripts/build_replication_package.py

Hand-written package files live in scripts/replication/ and are copied in. Re-running the
script rebuilds the package from scratch.
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
from pathlib import Path

from paper_source import paper_file

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "docs" / "replication-package"

CODE = ["src", "tests", "benchmark", "experiments", "formal", "examples", "scripts", "hpc"]
FILES = ["Makefile", "pyproject.toml", "requirements.txt", "requirements.lock"]
# Raw data the reported numbers are derived from (see paper_macro_index.json).
RAW = ["campaign-v3-final", "campaign-v3-final.log",              # S2 synthetic campaign
       "realistic-20261106T211001890754Z",                         # S3 Voyager replay
       "hpc/fir/am-20261107-060101",                                # S1 ExpeL-style slice
       "hpc/fir/am-20261107-080855",                                # S1 curation slice
       "hpc/fir/am-20261107-192325",                                # S1 late-fault slice
       "live-fir", "live-fir-curate", "live-fir-late",              # symlinks to the slices
       "live-qwen25-7b", "live-qwen25-7b.log", "live-qwen-thresholds.json"]  # threshold pilot
RESULTS = ["results/processed", "results/validation", "results/figures"]
SKIP_NAMES = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".hypothesis",
              "logs", "status.txt", "status.json", "build_replication_package.py", "replication",
              "build_paper_results.py",  # legacy writer superseded by paper_macros.py
              "verify_artifact.py",  # audits the typeset manuscript, which is not shipped
              "delivery_manifest.json",  # hashes of an earlier manuscript delivery
              "summary-campaign-20261106T210441873255Z.json"}  # summary of a superseded campaign
# The package ships no manuscript; paper_source.py then falls back to the shipped macro block.
BEGIN, END = "%% BEGIN GENERATED MACROS", "%% END GENERATED MACROS"
MACROS = "results/processed/paper_macros.tex"
OLD_PAPER_DIR = re.compile(r"docs/(?!paper/)[A-Z]{3,5}/")
PATCH = {"Makefile"}


def ignore(_dir: str, names: list[str]) -> set[str]:
    return {n for n in names if n in SKIP_NAMES or n.endswith(".pyc")}


def copy(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.is_symlink():
        os.symlink(os.readlink(src), dst)
    elif src.is_dir():
        shutil.copytree(src, dst, symlinks=True, ignore=ignore)
    else:
        shutil.copy2(src, dst)


def makefile(text: str) -> str:
    text = text.replace("\npaper:\n\tcd $(PAPER_DIR) && latexmk -pdf -interaction=nonstopmode -halt-on-error "
                        "-outdir=../../build/paper main.tex\n", "\n")
    text = "\n".join(line for line in text.split("\n")
                     if "PAPER_DIR" not in line and "Folder of the paper source" not in line)
    text = text.replace(" paper all\n", " all\n").replace(" macros paper\n", " macros\n")
    # build_paper_results.py is superseded; paper_macros.py covers its numbers.
    text = text.replace("\t$(PYTHON) scripts/build_paper_results.py\n", "")
    return text + (
        "\n# ── reviewer checks (replication package only) ──\n"
        "check:\n\tPYTHONPATH=src $(PYTHON) check_results.py\n")


def main() -> None:
    os.chdir(ROOT)
    if PKG.exists():
        shutil.rmtree(PKG)
    PKG.mkdir(parents=True)
    for name in CODE + FILES:
        copy(ROOT / name, PKG / name)
    for name in RAW:
        copy(ROOT / "results" / "raw" / name, PKG / "results" / "raw" / name)
    for name in RESULTS:
        copy(ROOT / name, PKG / name)
    # No manuscript in the package: ship the paper's generated number block as a data file.
    paper = paper_file().read_text()
    block = paper[paper.index(BEGIN):paper.index(END) + len(END)]
    (PKG / MACROS).write_text(block + "\n")
    for name in ("README.md", "check_results.py"):
        copy(ROOT / "scripts" / "replication" / name, PKG / name)
    for rel in PATCH:
        p = PKG / rel
        p.write_text(makefile(p.read_text()))
    # Recorded git status and source snapshots name the manuscript directory of the time; the
    # package ships no manuscript, so that directory is renamed to docs/paper in these copies.
    for f in (PKG / "results" / "raw").rglob("*"):
        if f.is_file() and f.suffix in {".json", ".py"} and f.stat().st_size < 5_000_000:
            text = f.read_text(errors="strict")
            new = OLD_PAPER_DIR.sub("docs/paper/", text)
            if new != text:
                f.write_text(new)
    for link in ("live-fir", "live-fir-curate", "live-fir-late"):
        assert (PKG / "results" / "raw" / link).resolve().is_dir(), link
    lines, total = [], 0
    for f in sorted(p for p in PKG.rglob("*") if p.is_file() and not p.is_symlink()):
        rel = f.relative_to(PKG).as_posix()
        if rel == "MANIFEST.sha256":
            continue
        total += f.stat().st_size
        lines.append(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {rel}")
    (PKG / "MANIFEST.sha256").write_text("\n".join(lines) + "\n")
    print(f"{len(lines)} files, {total / 2**20:.0f} MiB -> {PKG.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
