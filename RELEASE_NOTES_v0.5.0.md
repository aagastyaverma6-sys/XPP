# X++ v0.5.0 Release Notes – Standard Library Overhaul & Clean Update Release

**Release Date:** 17 Dec 2026 • **Branch:** `v0.5.0` • **Author:** Aagastya Verma (`aagastyaverma6-sys`) • **Site:** https://xpplang.vercel.app

X++ v0.5.0 is a major platform upgrade focused on **making every single standard library production-grade**, introducing a **clean update system** in the installer, and unveiling the **upgraded v0.5.0 neon-glass emblem**.

---

## Highlights in v0.5.0

1. **All 35 Standard Libraries Upgraded**:
   - Every module in `xpp_core/stdlib/` has been expanded, hardened, and verified across the 114-example suite.
   - New data structures (`LRUCache`, `PriorityQueue`, `Trie`, `Graph`), functional pipelines (`pipe`, `compose`, `retry`, `once`), SQLite query helpers (`create_table`, `insert`, `select`, `to_json`, `to_csv`), JSON path queries & diffs, Markdown CSV export, `Stopwatch` benchmarking, structured JSON logging, and expanded math/scientific/web/game/animation modules.
2. **Clean Update System (`--update`)**:
   - Removes every folder with `xpp` in its name and removes `.xp` files before installing the update.
   - Lets the user choose which `.xp` files to **keep** (via interactive CLI prompt, `--keep` / `--keep-all` flags, or the GUI checklist dialog).
3. **Upgraded Logo Icon**:
   - Brand-new v0.5.0 neon-glass squircle icon (`icons/xpp-logo-minimal.svg`, `icons/xpp-logo-*.png`, `icons/xpp.ico`, `icons/xpp.icns`, and VS Code file icons).
4. **Fresh v0.5.0 Documentation**:
   - Updated `README.md`, `CHANGELOG.md`, and `RELEASE_NOTES_v0.5.0.md` with legacy release notes removed.
