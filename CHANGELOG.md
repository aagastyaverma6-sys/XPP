# Changelog

## 0.5.2 - 2026-12-30

- Sync active project, installer and editor version strings.
- Add Windows native GameX drawing, input and timing support.
- Fix Windows ZJIT compiler detection and executable paths containing spaces.
- Correct indexed global assignments and mutable function parameters in native modes.
- Fix native determinant calculation for larger matrices.
- Replace several placeholder native results with explicit unsupported-operation errors.

Expand native numerical, symbolic, plotting and vector canvas support. Add cross-runtime regression tests. Interactive GUI behavior and some library edge cases remain incomplete.

## [0.5.0] - 2026-12-17
### Standard Library Overhaul (All 35 Modules)
- **Data & Functional Libs**: Upgraded `json` (`query`, `set_path`, `merge`, `flatten`, `diff`, `validate`), `csv` (`DictReader`, `DictWriter`, `parse_string`, `to_markdown`, `to_json`, `filter_rows`), `collections` (`LRUCache`, `PriorityQueue`, `Trie`, `Graph`, `ChainMap`, `group_by`, `frequency`), `itertools` (`chunk`, `window`, `deep_flatten`, `unique`, `pairwise`, `partition`, `transpose`), `functools` (`pipe`, `lru_cache`, `once`, `retry`, `tap`, `try_catch`).
- **System, Time & Testing Libs**: Upgraded `datetime` (`add_days`, `diff_seconds`, `parse`, `date_range`, `humanize`, `isoformat`), `re` (`compile`, `finditer`, `named_groups`, `extract_emails`, `extract_urls`, `is_email`, `is_ipv4`, `slugify`), `random` (`seed`, `uniform`, `gauss`, `weighted_choice`, `uuid4`, `token_hex`, `dice`), `time` (`Stopwatch`, `measure`, `format_duration`, `unix_ms`, `iso_now`), `logging` (`Logger`, `basicConfig`, structured JSON mode, file output, colorized levels), `unittest` (`assert_ne`, `assert_in`, `assert_none`, `assert_raises`, `MockFn`, `benchmark`), `shutil` (`disk_usage`, `make_archive`, `unpack_archive`, `dir_size`), `sqlite3` (`fetch_dicts`, `tables`, `columns`, `create_table`, `insert`, `select`, `count`, `to_json`, `to_csv`).
- **Math, Science, Web, Dev & Network Libs**: Upgraded `mathX`, `Xnum`, `Xlin`, `Xsci`, `XCAS`, `XCalculus`, `Xplotlib`, `ScrapeX`, `XWeb`, `XWview`, `GraphiX`, `XGUI`, `TerminX`, `Xin`, `GameX`, `Xanmin8`, `os`, `sys`, `pathlib`, `http`, `socket`, `urllib`.

### Clean Update System & Setup Engine
- Added `--update` mode to `tools/xpp_setup.py`, `setup.sh`, `setup.bat`, and `tools/setup.ps1`: removes every folder with `xpp` in its name and all unselected `.xp` files before installing the update.
- Added interactive `.xp` keep-selection in CLI (`--keep`, `--keep-all`) and a visual checklist dialog in `tools/xpp_setup_gui.py`.

### Brand & Tooling
- Upgraded the X++ v0.5.0 neon-glass squircle logo icon across SVG, PNG (16–1024px), `.ico`, `.icns`, and VS Code extension icons.
- Updated Xite IDE, CLI, XPM, VS Code extension, and build scripts to `0.5.0`.
