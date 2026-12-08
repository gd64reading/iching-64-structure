# Developer remediation — 0.1.2-candidate

Date: 2026-12-08. FROM: original V0.1.1 candidate ZIP, 30/30 SHA256 verified. Prior independent FIA report: FAIL (V011-FIA-008, actual Three.js runtime blocked); previously accepted math and static adjacency unchanged. GitHub V0.1.0 base: `8a374a043089ac59d35a0a7519de98f3846bd937`. Windows native clone and detached checkout of that commit succeeded, 23 files and clean worktree confirmed. This is developer remediation, not FIA closure or formal activation.

## Implemented and verified locally

- ASCII existing text preserved verbatim; numbered Chinese labels validated against the exact King Wen mapping (64 valid combinations and 4032 mismatched combinations), reject invalid numbers. Check every SVG text/title, all 64 orbit and Q6 foci; no invalid KW IDs and both previously corrupted captions retained.
- 25/25 Python tests passed (Python 3.13.5); original suite and previous remediation included. `scripts/iching.py` changed only its version constant compared with V0.1.1. Three generated JSON files updated to the new version; nine Chinese SVGs byte-identical to V0.1.1, all nine plus nine ASCII variants rendered with CairoSVG. ASCII contact sheet inspected.
- 5/5 Node tests passed (Node v22.16.0). Exact local six-spoke geometry independently separated in the display plane for all 64 foci, includes filters and neighbor spacing. The local view intentionally is not a 6D projection; fixed front view with rotation/pan disabled, zoom enabled. Overview retains original geometric projection and overlap warning. JS syntax checks passed.
- Added an optional real-browser smoke test, using Playwright installed separately, exercising real WebGL, mesh selection, zoom, overview rotation, filters, mode switching and missing-dependency fallback. Browser test is not counted among the 5 model tests.
- Local container GitHub and npm DNS blocked. Windows runtime results and candidate commit, if subsequently obtained, are recorded separately in the actual delivery receipt. Do not infer WebGL PASS from model tests or syntax checks. Python 3.9–3.11 and native Agent loading not verified in this build; historical upstream commit remains unverified as disclosed by V0.1.1.
- Independent re-audit PENDING; not installed, not formal current.
