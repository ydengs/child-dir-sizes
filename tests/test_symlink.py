import os
import tempfile
import unittest
from pathlib import Path

from src.dirsize import child_directory_sizes, directory_size


class SymlinkSafetyTest(unittest.TestCase):
    def test_symlink_file_not_counted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            child = root / 'alpha'
            child.mkdir()
            target = child / 'real.txt'
            target.write_bytes(b'x' * 10)
            link = child / 'link.txt'
            try:
                os.symlink(target, link)
            except (OSError, NotImplementedError):
                self.skipTest('symlinks unavailable')
            self.assertEqual(directory_size(child), 10)
            self.assertEqual(child_directory_sizes(root), [('alpha', 10)])
