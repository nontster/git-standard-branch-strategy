"""Stage repository Markdown documentation into .mkdocs-src/ for MkDocs build.

Keeps README.md, docs/, and external-assessment/ untouched in their original
repository paths so GitHub browsing and external-assessment/scripts/check-links.py
continue working identically while MkDocs builds from a clean child directory.
"""

from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAGE = ROOT / ".mkdocs-src"


def stage() -> None:
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)

    # Copy root README.md
    shutil.copy2(ROOT / "README.md", STAGE / "README.md")

    # Copy docs/
    shutil.copytree(ROOT / "docs", STAGE / "docs")

    # Copy external-assessment/ excluding helper scripts
    shutil.copytree(
        ROOT / "external-assessment",
        STAGE / "external-assessment",
        ignore=shutil.ignore_patterns("scripts", "*.py", "__pycache__"),
    )

    # Copy site stylesheets
    stylesheets = ROOT / "docs-site" / "stylesheets"
    if stylesheets.exists():
        shutil.copytree(stylesheets, STAGE / "stylesheets")


if __name__ == "__main__":
    stage()
    print(f"Staged documentation into {STAGE}")
