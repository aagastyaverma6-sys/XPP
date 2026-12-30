"""Check callback evaluation and default arguments across execution modes."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
VM = ROOT / "build" / ("xppvm.exe" if os.name == "nt" else "xppvm")


@unittest.skipUnless(VM.is_file(), "Build xppvm first")
class RuntimeCallbackTests(unittest.TestCase):
    def test_calculus_modes(self):
        program = """
use XCalculus
use Xsci
fn bowl(p):
  return p[0]*p[0] + 2*p[0]*p[1] + 3*p[1]*p[1]
end
fn square(x):
  return x*x
end
h = XCalculus.hessian(bowl, [2, 3])
out "cross", h[0][1]
out "cross2", h[1][0]
out "derivative", XCalculus.derivative(square, 3)
out "integral", XCalculus.integrate(square, 0, 1, 100)
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "callbacks.xp"
            path.write_text(program, encoding="utf-8")
            for mode in ("XCOM", "XITR", "ZCOM", "ZITR", "ZJIT"):
                with self.subTest(mode=mode):
                    proc = subprocess.run(
                        [sys.executable, str(ROOT / "x_engine.py"), "run", str(path), "--mode", mode],
                        cwd=ROOT, check=True, capture_output=True, text=True,
                        timeout=60,
                    )
                    lines = {}
                    for line in proc.stdout.splitlines():
                        parts = line.split()
                        if len(parts) == 2:
                            try:
                                lines[parts[0]] = float(parts[1])
                            except ValueError:
                                pass
                    self.assertAlmostEqual(lines["cross"], 2, places=4)
                    self.assertAlmostEqual(lines["cross2"], 2, places=4)
                    self.assertAlmostEqual(lines["derivative"], 6, places=5)
                    self.assertAlmostEqual(lines["integral"], 1 / 3, places=6)


if __name__ == "__main__":
    unittest.main()
