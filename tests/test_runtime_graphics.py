"""Vector canvas output across execution modes."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RuntimeGraphicsTests(unittest.TestCase):
    def test_canvas_svg(self):
        program = """
use GraphiX
c = GraphiX.Canvas(320, 240)
GraphiX.rect(c, 10, 20, 30, 40, "#ff0000")
GraphiX.circle(c, 50, 60, 10, "#00ff00")
out GraphiX.to_svg(c)
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "graphics.xp"
            path.write_text(program, encoding="utf-8")
            for mode in ("XCOM", "XITR", "ZCOM", "ZITR", "ZJIT"):
                with self.subTest(mode=mode):
                    proc = subprocess.run(
                        [sys.executable, str(ROOT / "x_engine.py"), "run", str(path), "--mode", mode],
                        cwd=ROOT, check=True, capture_output=True, text=True, timeout=60,
                    )
                    for expected in ("<svg", "<rect", "<circle", "#ff0000", "#00ff00"):
                        self.assertIn(expected, proc.stdout)


if __name__ == "__main__":
    unittest.main()
