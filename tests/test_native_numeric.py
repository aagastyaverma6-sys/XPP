"""Regression checks for native numerical library calls."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from xpp_core.native_bridge import preprocess_for_native


ROOT = Path(__file__).resolve().parents[1]
VM = ROOT / "build" / ("xppvm.exe" if os.name == "nt" else "xppvm")


@unittest.skipUnless(VM.is_file(), "Build xppvm first")
class NativeNumericTests(unittest.TestCase):
    def test_numeric_modes(self):
        source = """
use mathX
use Xlin
a = [[0, 2], [1, 3]]
out "det", Xlin.det(a)
out "solve", Xlin.solve(a, [4, 7])
out "inverse", Xlin.inv(a)
out "unchanged", a
out "floor", mathX.floor(-1.2)
out "hypot", mathX.hypot(3, 4)
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "numeric.xp"
            path.write_text(preprocess_for_native(source), encoding="utf-8")
            modes = ["zitr"]
            if any(shutil.which(c) for c in ("g++", "clang++", "c++")):
                modes.append("zjit")
            subprocess.run(
                [str(VM), "zcom", str(path), "-o", str(Path(tmp) / "numeric.xbc")],
                check=True, capture_output=True, text=True,
            )
            for mode in modes:
                with self.subTest(mode=mode):
                    result = subprocess.run(
                        [str(VM), mode, str(path)], check=True,
                        capture_output=True, text=True,
                    )
                    self.assertIn("det -2", result.stdout)
                    self.assertIn("solve [1, 2]", result.stdout)
                    self.assertIn("inverse [[-1.5, 1], [0.5, 0]]", result.stdout)
                    self.assertIn("unchanged [[0, 2], [1, 3]]", result.stdout)
                    self.assertIn("floor -2", result.stdout)
                    self.assertIn("hypot 5", result.stdout)


if __name__ == "__main__":
    unittest.main()
