#!/usr/bin/env python3
"""Rebuild every design in designs/ from the shared cv.yaml (Python 3.12+, RenderCV installed; see README.md)."""
from pathlib import Path
import shutil
import subprocess
import sys

root = Path(__file__).resolve().parent
designs = sorted((root / "designs").glob("*.yaml"))
for design in designs:
    theme = design.stem
    build = root / "build" / theme
    subprocess.run([sys.executable, "-m", "rendercv", "render", str(root / "cv.yaml"),
                    "--design", str(design), "--output-folder", str(build)], check=True)
    pdfs = sorted(build.glob("*.pdf"))
    if pdfs:
        shutil.copyfile(pdfs[0], build.parent / f"cv-{theme}.pdf")
    pngs = sorted(build.glob("*_1.png"))
    if pngs:
        (root / "previews").mkdir(exist_ok=True)
        shutil.copyfile(pngs[0], root / "previews" / f"{theme}.png")
print(f"Rebuilt {len(designs)} CV variants into {root / 'build'} (cv-<design>.pdf).")
