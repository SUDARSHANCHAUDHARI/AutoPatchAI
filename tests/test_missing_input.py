"""Missing input must give a clear error, not a traceback or an empty result."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


MAIN = Path(__file__).resolve().parents[1] / "main.py"


class MissingInputTests(unittest.TestCase):
    def assert_clear_error(self, *args: str, expected: str) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run([sys.executable, str(MAIN), *args], cwd=tmp, capture_output=True, text=True)
            self.assertEqual(2, result.returncode, result.stdout + result.stderr)
            self.assertIn(expected, result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual([], list(Path(tmp).iterdir()))

    def test_missing_manifest(self) -> None:
        self.assert_clear_error("requirements.txt", expected="input file not found: requirements.txt")

    def test_unsupported_manifest(self) -> None:
        self.assert_clear_error(str(MAIN), expected="unsupported file: ")


if __name__ == "__main__":
    unittest.main()
