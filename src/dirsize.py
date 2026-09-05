'''Report the total size of immediate child directories.'''

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Iterable

UNITS = ('B', 'KiB', 'MiB', 'GiB', 'TiB', 'PiB')


def human_size(size: int) -> str:
    '''Return a binary-unit string for a byte count.'''
    if size < 0:
        raise ValueError('size must be non-negative')
    value = float(size)
    for unit in UNITS:
        if value < 1024.0 or unit == UNITS[-1]:
            if unit == 'B':
                return f'{int(value)} B'
            return f'{value:.1f} {unit}'
        value /= 1024.0
    raise AssertionError('unreachable')


def directory_size(path: Path) -> int:
    '''Sum regular file sizes below path without following symlinks.'''
    total = 0
    for root, dirnames, filenames in os.walk(path, followlinks=False):
        root_path = Path(root)
        dirnames[:] = [
            name for name in dirnames if not (root_path / name).is_symlink()
        ]
        for name in filenames:
            file_path = root_path / name
            try:
                if file_path.is_symlink():
                    continue
                total += os.lstat(file_path).st_size
            except OSError:
                continue
    return total


def child_directory_sizes(root: Path) -> list[tuple[str, int]]:
    '''Return sorted child directory names and their byte totals.'''
    rows: list[tuple[str, int]] = []
    for child in sorted(root.iterdir(), key=lambda item: item.name):
        if child.is_symlink() or not child.is_dir():
            continue
        rows.append((child.name, directory_size(child)))
    return rows


def format_table(rows: Iterable[tuple[str, int]], human: bool = False) -> str:
    '''Format child directory rows as an aligned two-column table.'''
    materialized = list(rows)
    if not materialized:
        return 'no child directories'
    width = max(len(name) for name, _ in materialized)
    lines = []
    for name, size in materialized:
        shown = human_size(size) if human else str(size)
        lines.append(f'{name:<{width}}  {shown:>10}')
    return chr(10).join(lines)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    '''Parse command-line arguments for the dirsize entry point.'''
    parser = argparse.ArgumentParser(
        prog='dirsize',
        description='Print total sizes for immediate child directories.',
    )
    parser.add_argument('root', nargs='?', default='.', help='directory to inspect')
    parser.add_argument(
        '--human',
        action='store_true',
        help='show sizes in binary units such as MiB',
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    '''Run the CLI and return a process exit code.'''
    args = parse_args(argv)
    root = Path(args.root)
    if not root.exists():
        print(f'dirsize: not found: {root}', file=sys.stderr)
        return 2
    if not root.is_dir():
        print(f'dirsize: not a directory: {root}', file=sys.stderr)
        return 2
    print(format_table(child_directory_sizes(root), human=args.human))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
