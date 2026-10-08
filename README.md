# child-dir-sizes

`child-dir-sizes` reports the total size of every immediate child directory under a chosen root. It is a small Python utility for comparing disk usage without reading a full recursive listing by hand.

## Why this exists

- A quick answer to 'which child directory is using the space?'
- Predictable output for scripts and terminal review.
- No third-party packages; Python 3.10+ standard library only.

## Behaviour

- Only immediate child directories are listed.
- Files directly under the root are ignored.
- Symbolic links to files are not counted.
- Symbolic links to directories are not followed or listed.
- Sizes are reported in bytes unless `--human` is passed.
- Human-readable output uses binary units: `KiB`, `MiB`, `GiB`.
- Child directories are sorted by name for stable output.
- Unreadable files are skipped rather than aborting the walk.

## Usage

```sh
python src/dirsize.py . --human
```

Example output for an nginx log tree:

```text
access-logs   48.2 MiB
error-logs     3.7 MiB
archive       12.0 GiB
```

Without `--human`, the same rows are printed as integer byte counts.

## Caveats

- Directory entry metadata itself is not included in the totals.
- Sparse files are counted at their apparent size, not allocated blocks.
- Permission errors can make a subtree look smaller than it is.
- The tool reports totals; it does not delete, rotate, or compress anything.

## Tests

```sh
python -m unittest discover -s tests -v
```
