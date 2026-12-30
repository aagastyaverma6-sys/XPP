"""Native GUI component construction and HTML output."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RuntimeGUITests(unittest.TestCase):
    def test_components(self):
        program = """
use XGUI
win = XGUI.window("Control Panel", 600, 400)
button = XGUI.button("Start", "primary")
slider = XGUI.slider("Volume", 0, 100, 75)
win.add(XGUI.heading("Settings"))
win.add(button)
out win.render_html()
out slider["value"]
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "gui.xp"
            path.write_text(program, encoding="utf-8")
            for mode in ("ZCOM", "ZITR", "ZJIT"):
                with self.subTest(mode=mode):
                    proc = subprocess.run(
                        [sys.executable, str(ROOT / "x_engine.py"), "run", str(path), "--mode", mode],
                        cwd=ROOT, check=True, capture_output=True, text=True, timeout=60,
                    )
                    for expected in ("Control Panel", "<h1>Settings</h1>", "<button>Start</button>", "75"):
                        self.assertIn(expected, proc.stdout)


if __name__ == "__main__":
    unittest.main()
