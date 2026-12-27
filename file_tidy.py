#!/usr/bin/env python3
"""Sort files in a folder by file type or last-modified month.

The program previews changes by default. Add --apply to move the files.
"""

from __future__ import annotations

import argparse
import shutil
from datetime import datetime
from pathlib import Path


def group_for(path: Path, mode: str) -> str:
    """Return the folder name that should contain path."""
    if mode == "date":
        return datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m")

    suffix = path.suffix.lower().lstrip(".")
    return suffix.upper() if suffix else "No extension"


def unique_destination(path: Path) -> Path:
    """Pick a destination that won't overwrite an existing file."""
    if not path.exists():
        return path

    number = 2
    while True:
        candidate = path.with_name(f"{path.stem} ({number}){path.suffix}")
        if not candidate.exists():
            return candidate
        number += 1


def organize(folder: Path, mode: str, apply_changes: bool) -> int:
    """Preview or move the files directly inside folder; return file count."""
    folder = folder.expanduser().resolve()
    if not folder.is_dir():
        raise SystemExit(f"Not a folder: {folder}")

    script_path = Path(__file__).resolve()
    files = sorted(
        (item for item in folder.iterdir() if item.is_file() and item.resolve() != script_path),
        key=lambda item: item.name.lower(),
    )

    if not files:
        print("No files to organize.")
        return 0

    for source in files:
        destination_folder = folder / group_for(source, mode)
        destination = unique_destination(destination_folder / source.name)

        if apply_changes:
            destination_folder.mkdir(exist_ok=True)
            shutil.move(str(source), str(destination))
            print(f"Moved: {source.name} -> {destination_folder.name}/{destination.name}")
        else:
            print(f"Would move: {source.name} -> {destination_folder.name}/{destination.name}")

    if not apply_changes:
        print("Preview only. Run again with --apply to move these files.")
    return len(files)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Sort files in a folder by type or last-modified month."
    )
    parser.add_argument("folder", type=Path, help="folder whose files you want to sort")
    parser.add_argument(
        "--by",
        choices=("type", "date"),
        default="type",
        help="sort by file extension (default) or last-modified month",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="actually move files; without this option, only show a preview",
    )
    args = parser.parse_args()
    organize(args.folder, args.by, args.apply)


if __name__ == "__main__":
    main()
