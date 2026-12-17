"""Utility to remove empty folders under a target directory.

Usage:
    python Utils/delete_empty_folders.py /path/to/target [--dry-run] [--verbose] [--remove-root]

Features:
- Recursively removes empty directories (walks bottom-up).
- `--dry-run` lists what would be removed without deleting.
- `--remove-root` allows removal of the target root if it becomes empty.
"""
from __future__ import annotations

import argparse
import os
from typing import List


def remove_empty_dirs(root: str, *, dry_run: bool = False, verbose: bool = False, remove_root: bool = False) -> List[str]:
    """Remove empty directories under `root`.

    Returns a list of removed (or would-be-removed if dry_run=True) directory paths.
    """
    root = os.path.abspath(root)
    if not os.path.exists(root):
        raise FileNotFoundError(root)
    if not os.path.isdir(root):
        raise NotADirectoryError(root)

    removed: List[str] = []
    # Walk bottom-up so children are processed before parents
    for dirpath, dirnames, filenames in os.walk(root, topdown=False):
        # If directory has no files and no subdirectories, consider for removal
        if not dirnames and not filenames:
            # Optionally skip removing the root itself
            if os.path.abspath(dirpath) == root and not remove_root:
                if verbose:
                    print(f"skip root (would remove): {dirpath}")
                continue
            try:
                if dry_run:
                    removed.append(dirpath)
                    if verbose:
                        print(f"would remove: {dirpath}")
                else:
                    os.rmdir(dirpath)
                    removed.append(dirpath)
                    if verbose:
                        print(f"removed: {dirpath}")
            except Exception as exc:  # pragma: no cover - best-effort removal
                if verbose:
                    print(f"failed to remove {dirpath}: {exc}")
    return removed


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Remove empty folders under a target directory")
    p.add_argument("target", help="Target directory to scan for empty folders")
    p.add_argument("--dry-run", action="store_true", help="Don't actually delete, only list candidates")
    p.add_argument("--verbose", action="store_true", help="Print progress")
    p.add_argument("--remove-root", action="store_true", help="Allow removing the target root if it becomes empty")
    return p


def main(argv: List[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        removed = remove_empty_dirs(args.target, dry_run=args.dry_run, verbose=args.verbose, remove_root=args.remove_root)
    except (FileNotFoundError, NotADirectoryError) as e:
        print(f"error: {e}")
        return 2

    if args.dry_run:
        print(f"{len(removed)} directories would be removed")
    else:
        print(f"{len(removed)} directories removed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
