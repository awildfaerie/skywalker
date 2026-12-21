#!/usr/bin/env python3
"""Check the glibc symbol requirements of an ELF file or every ELF in a directory."""

import pathlib
import re
import subprocess
import sys


def main():
    if len(sys.argv) != 3:
        sys.exit("Usage: check-glibc.py PATH MAX_GLIBC_VERSION")

    root = pathlib.Path(sys.argv[1])
    if not root.exists():
        sys.exit(f"Path not found: {root}")
    maximum = tuple(int(part) for part in sys.argv[2].split("."))
    failures = []
    checked = 0

    paths = root.rglob("*") if root.is_dir() else [root]
    for path in paths:
        if not path.is_file() or path.is_symlink():
            continue
        with path.open("rb") as file:
            if file.read(4) != b"\x7fELF":
                continue
        checked += 1
        output = subprocess.run(
            ["readelf", "--version-info", "--wide", str(path)],
            check=True, capture_output=True, text=True,
        ).stdout
        needs = output.partition("Version needs section")[2]
        for version in re.findall(r"Name: GLIBC_(\d+(?:\.\d+)+)", needs):
            if tuple(int(part) for part in version.split(".")) > maximum:
                name = path.relative_to(root) if root.is_dir() else path
                failures.append(f"{name} requires GLIBC_{version}")

    if not checked:
        sys.exit("No ELF files found")
    if failures:
        sys.exit("\n".join(failures))
    print(f"Checked {checked} ELF files: glibc requirements are at most {sys.argv[2]}")


if __name__ == "__main__":
    main()
