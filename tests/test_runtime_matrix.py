"""Matrix operations across X++ execution modes."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RuntimeMatrixTests(unittest.TestCase):
    def test_matrix_modes(self):
        program = """
use Xlin
out "norm", Xlin.norm([3, -4], 1)
out "rank", Xlin.rank([[1, 2], [2, 4]])
out "chol", Xlin.cholesky([[4, 2], [2, 2]])[1][1]
out "power", Xlin.matrix_power([[1, 1], [0, 1]], 3)[0][1]
out "frob", Xlin.frobenius_norm([[3, 0], [0, 4]])
out "sym", Xlin.is_symmetric([[1, 2], [2, 1]])
q = Xlin.qr([[1, 0], [0, 2]])
out "qr", q["R"][1][1]
l = Xlin.lu([[0, 2], [1, 3]])
out "pivot", l["P"][0][1]
out "angle", Xlin.angle([1, 0], [0, 1])
e = Xlin.eig([[2, 0], [0, 3]], 3)
out "eig", e["values"][1]
s = Xlin.svd([[2, 0], [0, 3]], 3)
out "singular", s[1][0]
out "pinv", Xlin.pinv([[2, 0], [0, 4]])[0][0]
out "expm", Xlin.expm([[0, 0], [0, 0]])[0][0]
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "matrix.xp"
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
                    for key, expected in (("norm", 7), ("rank", 1), ("chol", 1),
                                          ("power", 3), ("frob", 5), ("qr", 2),
                                          ("pivot", 1), ("angle", 1.5707963268), ("eig", 3), ("singular", 3), ("pinv", 0.5), ("expm", 1)):
                        self.assertAlmostEqual(float(values[key]), expected, places=6)
                    self.assertEqual(values["sym"], "true")


if __name__ == "__main__":
    unittest.main()
