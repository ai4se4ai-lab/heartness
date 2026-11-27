"""Locate the paper's LaTeX source without hard-coding its folder.

Order: the PAPER_TEX environment variable; the single docs/<folder>/main.tex; in the replication
package, which ships no manuscript, the generated macro block results/processed/paper_macros.tex.
"""
from __future__ import annotations

import os
from pathlib import Path

PACKAGE_MACROS = Path("results/processed/paper_macros.tex")


def paper_file() -> Path:
    if os.environ.get("PAPER_TEX"):
        return Path(os.environ["PAPER_TEX"])
    found = sorted(Path("docs").glob("*/main.tex"))
    if len(found) == 1:
        return found[0]
    if not found and PACKAGE_MACROS.exists():
        return PACKAGE_MACROS
    raise FileNotFoundError(f"set PAPER_TEX; paper sources found: {[str(p) for p in found]}")
