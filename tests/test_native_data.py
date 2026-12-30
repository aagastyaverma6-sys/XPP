"""Cross-runtime tests for native data libraries."""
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
class NativeDataTests(unittest.TestCase):
    def test_data_libraries(self):
        source = """
use json
use csv
use itertools
data = {"name": "Ada", "items": [1, true, nil]}
encoded = json.dumps(data)
decoded = json.loads(encoded)
out "name", decoded["name"]
out "fallback", json.safe_loads("bad", "ok")
rows = [["name", "value"], ["Ada", "a,b"]]
parsed = csv.reader(csv.writer(rows))
out "cell", parsed[1][1]
out "combinations", itertools.combinations([1, 2, 3], 2)
out "pairs", itertools.pairwise([1, 2, 3])
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.xp"
            path.write_text(preprocess_for_native(source), encoding="utf-8")
            modes = ["zitr"]
            if any(shutil.which(c) for c in ("g++", "clang++", "c++")):
                modes.append("zjit")
            subprocess.run(
                [str(VM), "zcom", str(path), "-o", str(Path(tmp) / "data.xbc")],
                check=True, capture_output=True, text=True,
            )
            for mode in modes:
                with self.subTest(mode=mode):
                    result = subprocess.run(
                        [str(VM), mode, str(path)], check=True,
                        capture_output=True, text=True,
                    )
                    self.assertIn("name Ada", result.stdout)
                    self.assertIn("fallback ok", result.stdout)
                    self.assertIn("cell a,b", result.stdout)
                    self.assertIn("combinations [[1, 2], [1, 3], [2, 3]]", result.stdout)
                    self.assertIn("pairs [[1, 2], [2, 3]]", result.stdout)


if __name__ == "__main__":
    unittest.main()
