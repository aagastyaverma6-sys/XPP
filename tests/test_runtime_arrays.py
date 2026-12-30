"""Array operations across execution modes."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RuntimeArrayTests(unittest.TestCase):
    def test_arrays(self):
        program = """
use Xnum
a = Xnum.reshape([[1, 2], [3, 4]], [4, 1])
out "reshape", a[3][0]
b = Xnum.dot([[1, 2], [3, 4]], [[5, 6], [7, 8]])
out "dot", b[1][1]
out "sum", Xnum.sum([[1, 2], [3, 4]])
out "mean", Xnum.mean([[1, 2], [3, 4]], 1)[1]
out "std", Xnum.std([1, 2, 3])
out "median", Xnum.median([3, 1, 2])
out "flip", Xnum.flip([1, 2, 3])[0]
out "clip", Xnum.clip([[1, 5], [2, 9]], 2, 6)[1][1]
out "hist", Xnum.histogram([1, 2, 3, 4], 2)[0][1]
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "arrays.xp"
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
                    for key, expected in (("reshape", 4), ("dot", 50), ("sum", 10),
                                          ("mean", 3.5), ("std", (2 / 3) ** 0.5),
                                          ("median", 2), ("flip", 3), ("clip", 6), ("hist", 2)):
                        self.assertAlmostEqual(float(values[key]), expected, places=6)


if __name__ == "__main__":
    unittest.main()
