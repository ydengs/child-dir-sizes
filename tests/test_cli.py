import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from src.dirsize import main


class MainTest(unittest.TestCase):
    def test_missing_root_returns_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / 'missing'
            stderr = io.StringIO()
            with redirect_stderr(stderr):
                code = main([str(missing)])
            self.assertEqual(code, 2)
            self.assertIn('not found', stderr.getvalue())

    def test_file_root_returns_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            file_path = Path(tmp) / 'file.txt'
            file_path.write_text('x')
            stderr = io.StringIO()
            with redirect_stderr(stderr):
                code = main([str(file_path)])
            self.assertEqual(code, 2)
            self.assertIn('not a directory', stderr.getvalue())

    def test_human_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            child = root / 'logs'
            child.mkdir()
            (child / 'access.log').write_bytes(b'x' * 2048)
            stdout = io.StringIO()
            with redirect_stdout(stdout):
                code = main([str(root), '--human'])
            self.assertEqual(code, 0)
            self.assertIn('logs', stdout.getvalue())
            self.assertIn('2.0 KiB', stdout.getvalue())

    def test_byte_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            child = root / 'cache'
            child.mkdir()
            (child / 'item.bin').write_bytes(b'1234')
            stdout = io.StringIO()
            with redirect_stdout(stdout):
                code = main([str(root)])
            self.assertEqual(code, 0)
            self.assertIn('cache', stdout.getvalue())
            self.assertIn('4', stdout.getvalue())
