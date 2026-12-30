"""Symbolic algebra across execution modes."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RuntimeCASTests(unittest.TestCase):
    def test_symbolic_modes(self):
        program = """
use XCAS
d = XCAS.diff("x^3 + 4*x^2 - 5*x + 7", "x")
out "derivative", XCAS.eval(d, {"x": 2})
out "linear", XCAS.solve_linear("3*x - 12 = 0", "x")
out "integral", XCAS.eval(XCAS.integrate("x^2", "x"), {"x": 3})
out "degree", XCAS.degree("3*x^4 + x")
out "expanded", XCAS.eval(XCAS.expr(XCAS.expand("(x+2)*(x+3)")), {"x": 2})
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "cas.xp"
            path.write_text(program, encoding="utf-8")
            for mode in ("XCOM", "XITR", "ZCOM", "ZITR", "ZJIT"):
                with self.subTest(mode=mode):
                    proc = subprocess.run(
                        [sys.executable, str(ROOT / "x_engine.py"), "run", str(path), "--mode", mode],
                        cwd=ROOT, check=True, capture_output=True, text=True, timeout=60,
                    )
                    values = {}
                    for line in proc.stdout.splitlines():
                        parts = line.split()
                        if len(parts) == 2:
                            values[parts[0]] = parts[1]
                    for key, expected in (("derivative", 23), ("linear", 4), ("integral", 9),
                                          ("degree", 4), ("expanded", 20)):
                        self.assertAlmostEqual(float(values[key]), expected)


if __name__ == "__main__":
    unittest.main()
