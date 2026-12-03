#!/usr/bin/env python3
"""Fast local/CI checks for the course notebooks and generated site."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import nbformat

COURSE_DIR = Path(__file__).resolve().parents[1]
DIST_DIR = COURSE_DIR / "website" / "dist"


def check_notebooks() -> list[str]:
    errors = []
    for path in sorted(COURSE_DIR.glob("[0-9][0-9] -*/*.ipynb")):
        try:
            notebook = nbformat.read(path, as_version=4)
            nbformat.validate(notebook)
        except Exception as exc:
            errors.append("%s: invalid notebook (%s)" % (path.relative_to(COURSE_DIR), exc))
            continue
        for cell_index, cell in enumerate(notebook.cells):
            if cell.cell_type != "code":
                continue
            for output in cell.get("outputs", []):
                if output.output_type == "error" and "raises-exception" not in cell.metadata.get("tags", []):
                    errors.append(
                        "%s: unexpected error output in cell %d"
                        % (path.relative_to(COURSE_DIR), cell_index)
                    )
    return errors


def check_site() -> list[str]:
    required = (
        "index.html",
        "syllabus.html",
        "guides.html",
        "exercises.html",
        "assets/search-index.js",
    )
    return [
        "website/dist/%s was not generated" % item
        for item in required
        if not (DIST_DIR / item).is_file()
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args(argv)

    errors = check_notebooks()
    errors.extend(check_site())
    if errors:
        print("CI smoke test failed:")
        for error in errors:
            print(" - %s" % error)
        return 1
    print("CI smoke test passed: notebooks validate and website core pages exist.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
