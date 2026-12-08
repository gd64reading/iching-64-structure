# Optional Three.js viewer

From the repository root, with Node.js 18+ and npm:

```sh
npm --prefix viewer install
npm --prefix viewer test
python -m http.server 8000 --bind 127.0.0.1
```

Open http://127.0.0.1:8000/viewer/ in a WebGL-capable browser. Stop the local server when done. No CDN, telemetry, remote service or npm dependency is needed by the Python Skill. The optional viewer uses the exact pinned Three.js 0.169.0 package (matching the upstream reference's minor version); its installation requires npm registry access. Dependency installation and actual WebGL rendering must be verified in an environment with network access. See TEST_REPORT.md for verified runtime coverage; local build registry was inaccessible.

Default mode uses an exact local star with six separate radial spokes and numeric vertex/line labels, not projected coordinates. Fixed front view (rotation and panning disabled) keeps the spokes distinct; zoom is enabled. Overview enables rotation and zoom. Click a node or use the focus selector and keyboard-accessible neighbor list; filter by a changed line. Overview shows all 64 nodes and 192 edges, whose projection can overlap. The authoritative adjacency is the validated Python-generated graph JSON and exact list, not apparent projected geometry. The static SVG uses an adjacency matrix and separate star instead of projected lines. If WebGL or Three.js fails, the exact list remains functional (served HTTP and graph required). Numerical KW/v labels remain readable without CJK fonts. This is not a six-dimensional physical rendering or a prediction system; no Remotion/video renderer is included.

Optional browser smoke test (Playwright installed separately, not a core dependency): set `NODE_PATH` to the isolated Playwright installation’s `node_modules`, then run `node viewer/browser-smoke.cjs`. Set `BROWSER_CHANNEL` to `msedge` or `chrome` for an installed browser, or leave unset to use Playwright Chromium. Set `BROWSER_EVIDENCE_DIR` to retain screenshots. The test exercises local and global interactions and a deliberately unavailable Three.js import.
