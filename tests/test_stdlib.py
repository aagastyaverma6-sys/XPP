"""
Comprehensive Test Suite for X++ v0.5.0 Standard Libraries & Core Engine.
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["XPP_HEADLESS"] = "1"
os.environ["XPP_NO_AUTO_SHOW"] = "1"

from xpp_core.stdlib import STDLIB_MODULE_NAMES, get_stdlib


class TestAllStdlibsLoad(unittest.TestCase):
    def test_all_36_modules_load(self):
        self.assertGreaterEqual(len(STDLIB_MODULE_NAMES), 35)
        for name in STDLIB_MODULE_NAMES:
            mod = get_stdlib(name)
            self.assertIsNotNone(mod, f"Failed to load stdlib module: {name}")


class TestCoreStdlibs(unittest.TestCase):
    def test_json(self):
        j = get_stdlib("json")
        s = j.dumps({"a": 1, "b": {"c": 2}})
        self.assertEqual(j.loads(s)["b"]["c"], 2)
        self.assertEqual(j.query_path({"b": {"c": 9}}, "b.c"), 9)
        self.assertEqual(j.flatten({"a": {"b": 1}}), {"a.b": 1})
        self.assertEqual(j.diff({"a": 1}, {"a": 2, "b": 3})["a"], {"from": 1, "to": 2})
        self.assertTrue(j.has_keys({"x": 1, "y": 2}, ["x", "y"]))
        self.assertEqual(j.safe_loads("{bad", default={}), {})

    def test_csv(self):
        c = get_stdlib("csv")
        rows = [["name", "score"], ["Alice", "95"], ["Bob", "88"]]
        txt = c.writer(rows)
        parsed = c.reader(txt)
        self.assertEqual(parsed[1][0], "Alice")
        dicts = c.read_dicts(txt)
        self.assertEqual(dicts[0]["score"], "95")
        self.assertIn("| Alice | 95 |", c.to_markdown_table(rows))
        with tempfile.TemporaryDirectory() as td:
            fp = os.path.join(td, "t.csv")
            c.write_file(fp, rows)
            c.append_row(fp, ["Cara", "99"])
            self.assertEqual(len(c.reader(fp)), 4)

    def test_sqlite3(self):
        sq = get_stdlib("sqlite3")
        conn = sq.connect(":memory:")
        conn.create_table("users", {"id": "INTEGER PRIMARY KEY", "name": "TEXT"})
        conn.insert("users", {"id": 1, "name": "Ada"})
        conn.upsert("users", {"id": 1, "name": "Ada Lovelace"}, conflict_col="id")
        self.assertEqual(conn.select("users")[0]["name"], "Ada Lovelace")
        self.assertEqual(conn.count("users"), 1)
        conn.close()

    def test_pathlib_and_os_and_shutil(self):
        pl = get_stdlib("pathlib")
        os_m = get_stdlib("os")
        sh = get_stdlib("shutil")
        with tempfile.TemporaryDirectory() as td:
            p = pl.Path(td).joinpath("hello.txt")
            p.write_text("hi")
            p.append_text("!")
            self.assertEqual(p.read_text(), "hi!")
            self.assertEqual(p.lines(), ["hi!"])
            self.assertTrue(os_m.path_isfile(str(p)))
            self.assertGreater(sh.dir_size(td), 0)

    def test_socket_and_urllib_and_http(self):
        sock = get_stdlib("socket")
        port = sock.get_free_port()
        self.assertIsInstance(port, int)
        self.assertGreater(port, 0)
        s = sock.socket()
        s.close()

        ur = get_stdlib("urllib")
        u = ur.build_url("https://example.com/api", {"q": "xpp", "v": "5"})
        self.assertTrue(ur.is_valid_url(u))
        self.assertEqual(ur.strip_query(u), "https://example.com/api")

        hp = get_stdlib("http")
        res = hp.Client().get("http://127.0.0.1:1/nope")
        self.assertEqual(res["status"], 0)
        self.assertIn("error", res)

    def test_collections_itertools_functools_re_random(self):
        col = get_stdlib("collections")
        c = col.Counter(["a", "b", "a"])
        self.assertEqual(c["a"], 2)
        lru = col.LRUCache(2)
        lru.put("k1", 1)
        lru.put("k2", 2)
        lru.get("k1")
        lru.put("k3", 3)
        self.assertIsNone(lru.get("k2"))

        it = get_stdlib("itertools")
        self.assertEqual(list(it.batched([1, 2, 3, 4], 2)), [[1, 2], [3, 4]])

        ft = get_stdlib("functools")
        fn = ft.compose(lambda x: x + 1, lambda x: x * 2)
        self.assertEqual(fn(3), 7)

        rm = get_stdlib("re")
        self.assertEqual(rm.extract_emails("hi a@b.com!"), ["a@b.com"])

        rnd = get_stdlib("random")
        rnd.seed(42)
        self.assertIn(rnd.choice([10, 20]), [10, 20])


class TestScientificAndVisualStdlibs(unittest.TestCase):
    def test_math_xnum_xlin_xsci_xcas_xcalculus(self):
        mx = get_stdlib("mathX")
        self.assertEqual(mx.gcd(12, 18), 6)
        self.assertAlmostEqual(mx.sin(0), 0.0)

        xn = get_stdlib("Xnum")
        a = xn.array([1.0, 2.0, 3.0, 4.0])
        self.assertAlmostEqual(xn.mean(a), 2.5)

        xl = get_stdlib("Xlin")
        self.assertEqual(xl.dot([1, 2], [3, 4]), 11)

        xs = get_stdlib("Xsci")
        root = xs.bisection(lambda x: x * x - 4, 0, 5)
        self.assertAlmostEqual(root["x"], 2.0, places=4)

        xc = get_stdlib("XCAS")
        self.assertIsNotNone(xc.diff("x^2 + 3*x", "x"))

        xcal = get_stdlib("XCalculus")
        self.assertAlmostEqual(xcal.derivative(lambda x: x ** 3, 2.0), 12.0, places=3)

    def test_graphix_xplotlib_xgui_xwview_xanmin8_gamex_terminx(self):
        gx = get_stdlib("GraphiX")
        cv = gx.create_canvas(300, 200)
        gx.circle(cv, 100, 100, 40, "#38bdf8")
        self.assertIn("<circle", cv.to_svg())

        xp = get_stdlib("Xplotlib")
        xp.figure()
        xp.plot_2d([0, 1, 2], [0, 1, 4], "Parabola")
        self.assertIn("<svg", xp.render_svg())

        xg = get_stdlib("XGUI")
        w = xg.window("Test", 400, 300)
        w.add(xg.button("Click"))
        self.assertIn("Click", w.render_html())

        xw = get_stdlib("XWview")
        wv = xw.create_window("App", 600, 400, "<h1>Hi</h1>")
        self.assertEqual(wv["title"], "App")

        xa = get_stdlib("Xanim8")
        sc = xa.Scene("Anim", 320, 180)
        sc.add(xa.Circle(1.0, "#38bdf8"))
        self.assertIn("<circle", sc.render_svg())
        self.assertIsNotNone(get_stdlib("Xanmin8"))

        gm = get_stdlib("GameX")
        self.assertTrue(gm.aabb_collision((0, 0, 10, 10), (5, 5, 10, 10)))

        tx = get_stdlib("TerminX")
        self.assertIn("OK", tx.badge("OK", "green"))


if __name__ == "__main__":
    unittest.main()
