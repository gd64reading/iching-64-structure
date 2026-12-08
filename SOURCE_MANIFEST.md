# Source manifest

- Upstream repository: https://github.com/jianxinss/iching-64-motion (jianxinss / @voidJan)
- Data and relationships: https://raw.githubusercontent.com/jianxinss/iching-64-motion/main/src/g/data.ts — read 2026-12-08; conventional lookup, transforms, eight palaces, months.
- Square and circle coordinate conventions: https://raw.githubusercontent.com/jianxinss/iching-64-motion/main/src/g/b.tsx — read 2026-12-08.
- License: https://raw.githubusercontent.com/jianxinss/iching-64-motion/main/LICENSE — read 2026-12-08; MIT code, proprietary fonts excluded.
- Skill specification: https://agentskills.io/specification — read 2026-12-08.

The upstream repository was inspected through public source pages on `main`; a commit SHA could not be retrieved from the attempted commit endpoints. Therefore the upstream revision is UNPINNED; do not represent it as a reproducible pinned upstream snapshot. This package contains a Python adaptation, not a vendored copy of the Remotion application. The upstream notice is retained. No fonts, audio, or video are redistributed. The canonical ancient textual editions have not been independently collated. Conventional lookup fixtures and exhaustive mathematical consistency tests are included, but are not a historical critical-edition audit. Full Sequence Commentary, production animation renderer, soundtrack and project integration are excluded from this candidate. The selected timing values and diagram styling are newly designed examples, not upstream timings. No claim of prediction effectiveness is made.

## Remediation reference baseline (not original development revision)

Reference Commit: `e6803c1aeb44b254b6c7c02f67f74f2e2b3bc9b9` (jianxinss/iching-64-motion). On 2026-12-08 the GitHub connector retrieved the commit and the three exact files at that ref. Immutable Git blob IDs (SHA-1 Git object IDs, not SHA256):

- `src/g/data.ts`: `6e40eba9a2d9d8b783b8550a635ae65584f53529`
- `src/g/b.tsx`: `7323c976bc52ab4146fa95c385b2a556950edaeb`
- `LICENSE`: `97a890231b79bc19a58582bd8d4902d7711edf4b`

This pins a reproducible **new reference baseline** only. Original development revision remains UNVERIFIED; no claim is made that this is the historical original. Candidate base: gd64reading/iching-64-structure commit `8a374a043089ac59d35a0a7519de98f3846bd937` (manifest verified). New optional viewer depends on Three.js 0.169.0 (MIT per upstream project, verify installed dependency license at installation); not vendored. Source changes are published under the package MIT license; no assertion of copyright ownership beyond rights actually held by contributors. No proprietary font files are distributed.
