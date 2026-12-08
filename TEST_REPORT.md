# Local test report

Date: 2026-12-08. Candidate 0.1.0. Status: LOCAL_TEST_PASS / INDEPENDENT_AUDIT_PENDING / NOT_INSTALLED.

Python 3.13.5

Command: `python -m unittest discover -s tests -v`

```text
test_catalog_asset (test_assets.Assets.test_catalog_asset) ... ok
test_skill_header (test_assets.Assets.test_skill_header) ... ok
test_svg_assets (test_assets.Assets.test_svg_assets) ... ok
test_timeline (test_assets.Assets.test_timeline) ... ok
test_all_changes (test_iching.Structure.test_all_changes) ... ok
test_catalog (test_iching.Structure.test_catalog) ... ok
test_cli (test_iching.Structure.test_cli) ... ok
test_generation (test_iching.Structure.test_generation) ... ok
test_graph (test_iching.Structure.test_graph) ... ok
test_invalid (test_iching.Structure.test_invalid) ... ok
test_king_wen_pairs (test_iching.Structure.test_king_wen_pairs) ... ok
test_layouts (test_iching.Structure.test_layouts) ... ok
test_messages (test_iching.Structure.test_messages) ... ok
test_nuclear (test_iching.Structure.test_nuclear) ... ok
test_palaces (test_iching.Structure.test_palaces) ... ok
test_transformations (test_iching.Structure.test_transformations) ... ok

----------------------------------------------------------------------
Ran 16 tests in 14.101s

OK
```

Coverage: 64-value round-trip, 4096 ordered pairs, 4096 four-state casts, all 192 graph edges, both involutions and commutation, 64→16→4 nuclear images, 32 King Wen pairs, eight complete palace fixtures, twelve message hexagrams, layout antipodes, invalid inputs, CLI subprocesses, 64 catalog records, nine SVG XML files and seven event timelines. SVG files were structurally parsed and compared to generated output; no visual/browser rendering inspection or host Agent installation test was performed. Python 3.9+ is the design target, not a tested multi-version matrix.

Independent audit gates: verify upstream pinned SHA and notices; compare all 64 names/upper/lower pairs to an independent received-text edition; verify eight palace and monthly conventions from designated sources; reproduce tests in target environment; inspect SVG rendering with CJK fonts; check host Skill loading; compare target project encoding contracts before integration. No activation or formal-current status is implied.
