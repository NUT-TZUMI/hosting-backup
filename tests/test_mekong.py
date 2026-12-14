"""Run the isolated media checks through the existing unittest discovery job."""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class MekongMediaTests(unittest.TestCase):
    def test_renderer(self):
        result = subprocess.run(
            ["node", "--test", "tools/mekong/heart.test.mjs"],
            cwd=ROOT, capture_output=True, text=True, timeout=30, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_raw_export(self):
        result = subprocess.run(
            ["node", "tools/mekong/frames.mjs", "384", "2", "30"],
            cwd=ROOT, capture_output=True, timeout=15, check=True,
        )
        size = 384 * 240 * 4
        self.assertEqual(len(result.stdout), 2 * size)
        self.assertNotEqual(result.stdout[:size], result.stdout[size:])
