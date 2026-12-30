"""Native animation scene and shape checks."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RuntimeAnimationTests(unittest.TestCase):
    def test_scene(self):
        program = """
use Xanim8
circle = Xanim8.Circle(10, "#ff0000")
circle.shift([5, 6, 0])
circle.scale(2)
scene = Xanim8.Scene()
scene.add(circle)
scene.play(Xanim8.FadeIn(circle))
scene.wait()
out circle["position"][0]
out circle["scale_factor"]
out len(scene["timeline"])
out Xanim8.render_svg(scene)
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scene.xp"
            path.write_text(program, encoding="utf-8")
            for mode in ("ZCOM", "ZITR", "ZJIT"):
                with self.subTest(mode=mode):
                    proc = subprocess.run(
                        [sys.executable, str(ROOT / "x_engine.py"), "run", str(path), "--mode", mode],
                        cwd=ROOT, check=True, capture_output=True, text=True, timeout=60,
                    )
                    self.assertIn("<circle", proc.stdout)
                    self.assertIn("r='20'", proc.stdout)
                    self.assertIn("stroke='#ff0000'", proc.stdout)


if __name__ == "__main__":
    unittest.main()
