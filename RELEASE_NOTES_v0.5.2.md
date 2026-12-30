# X++ v0.5.2 Release Notes – Runtime & Library Compatibility

**Release Date:** 30 Dec 2026 • **Branch:** `0.5.2` • **Author:** Aagastya Verma (`aagastyaverma6-sys`) • **Site:** https://xpplang.vercel.app

---

## Highlights

### 1. Native runtime improvements
- Expanded native support for numerical arrays, linear algebra, calculus and symbolic expressions.
- Added vector canvas and plotting output, GUI component construction and animation scene support.
- Fixed ZJIT string-to-float conversion, Windows compiler discovery and paths containing spaces.
- Added native GameX window drawing, timing and keyboard input on Windows.

### 2. Regression checks
- Added tests for arrays, matrices, calculus, symbolic math, vector graphics, plotting and native data operations.
- Tested the covered cases across XCOM, XITR, ZCOM, ZITR and ZJIT where applicable.

### Known limitations
Full library parity is still in progress. Interactive GUI behavior and some array and symbolic edge cases remain unverified or incomplete. The tests cover selected operations, not every API.

---

## Binaries

- `xppvm.exe` — Windows native VM.
- `setup.exe` — Windows setup program.
- `XPP-v0.5.2-source.zip` — source snapshot.
- `xppvm-support.zip` — runtime headers for ZJIT compilation. Extract beside `xppvm.exe` when running it outside the project build directory.

## Upgrading

Download the source archive and Windows setup from the release assets. Extract the archive and run setup, or follow the installation instructions in README.md.

**Full diff:** `v0.5.1...v0.5.2` • **License:** GPL-3.0 • **Author:** Aagastya Verma / Atom Software
