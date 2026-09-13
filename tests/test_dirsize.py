import tempfile
import unittest
from pathlib import Path

from src.dirsize import child_directory_sizes, directory_size, format_table, human_size


class HumanSizeTest(unittest.TestCase):
    def test_zero_bytes(self):
        self.assertEqual(human_size(0), '0 B')

    def test_binary_units(self):
        self.assertEqual(human_size(1536), '1.5 KiB')
        self.assertEqual(human_size(1024 * 1024), '1.0 MiB')

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            human_size(-1)


class DirectorySizeTest(unittest.TestCase):
    def test_sums_nested_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            child = root / 'alpha'
            nested = child / 'nested'
            nested.mkdir(parents=True)
            (child / 'a.txt').write_bytes(b'1234')
            (nested / 'b.txt').write_bytes(b'123456')
            self.assertEqual(directory_size(child), 10)

    def test_ignores_missing_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(directory_size(Path(tmp) / 'missing'), 0)


class ChildDirectorySizesTest(unittest.TestCase):
    def test_sorts_and_ignores_direct_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'zeta').mkdir()
            (root / 'alpha').mkdir()
            (root / 'alpha' / 'a.txt').write_bytes(b'123')
            (root / 'loose.txt').write_bytes(b'1')
            self.assertEqual(child_directory_sizes(root), [('alpha', 3), ('zeta', 0)])

    def test_empty_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(child_directory_sizes(Path(tmp)), [])


class FormatTableTest(unittest.TestCase):
    def test_empty_rows(self):
        self.assertEqual(format_table([]), 'no child directories')

    def test_human_rows(self):
        rendered = format_table([('logs', 2048)], human=True)
        self.assertIn('logs', rendered)
        self.assertIn('2.0 KiB', rendered)
