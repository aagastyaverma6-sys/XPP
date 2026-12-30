"""Non-interactive plotting checks."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RuntimePlotTests(unittest.TestCase):
    def test_ascii_modes(self):
        program = """
use Xplotlib
out Xplotlib.render_ascii([1, 2, 3], 8, 4)
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plot.xp"
            path.write_text(program, encoding="utf-8")
            for mode in ("XCOM", "XITR", "ZCOM", "ZITR", "ZJIT"):
                with self.subTest(mode=mode):
                    proc = subprocess.run(
                        [sys.executable, str(ROOT / "x_engine.py"), "run", str(path), "--mode", mode],
                        cwd=ROOT, check=True, capture_output=True, text=True, timeout=60,
                    )
                    self.assertIn("+", proc.stdout)

    def test_native_svg(self):
        program = """
use Xplotlib
Xplotlib.plot([0, 1], [1, 2])
Xplotlib.scatter([0], [1])
out Xplotlib.render_svg(nil, 320, 240)
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plot.xp"
            path.write_text(program, encoding="utf-8")
            for mode in ("ZCOM", "ZITR", "ZJIT"):
                with self.subTest(mode=mode):
                    proc = subprocess.run(
                        [sys.executable, str(ROOT / "x_engine.py"), "run", str(path), "--mode", mode],
                        cwd=ROOT, check=True, capture_output=True, text=True, timeout=60,
                    )
                    self.assertIn("<polyline", proc.stdout)
                    self.assertIn("<circle", proc.stdout)


if __name__ == "__main__":
    unittest.main()
