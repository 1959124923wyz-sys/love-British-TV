# Permanent public-route release gate (Editor 92, #834)

## Scope and publication contract
The existing #834 candidate remains independent of #833. The seven source-matched overlays in ROUTE_CONTINUITY_GEOMETRY_20261207.json must remain byte-equivalent; no archival route, event, territory, source or story record is changed in this extension.

- `scripts/public_route_inventory.cjs` discovers all tracked/new data JSON files with a top-level routes array, not a list of 28 IDs or a fixed range of batch numbers. This deliberately also audits potential public inputs before they enter the ordinary registry. It resolves source IDs and writes an exact per-file/ID/source fingerprint and the actual production display geometry.
- `atlasStoryBridge.publicRouteAuditCatalog()` returns detached copies of all routes eligible in the actual loaded ordinary map across supported years and the three existing calendar modes. Renderer and catalog use one eligibility function; browser asserts every runtime record has a discovered audited input, and every route-only dossier intended for publication is present in that real registry. Suppressed old Drake duplicates do not become newly public.
- `scripts/public_route_release_gate.py` checks exact projected edges against the independent GSHHS-intermediate and repository Natural Earth 110m masks, splits genuine world-wrap edges at ±180 in projected space, and fails on newly introduced or changed anomalies. Modern coastline is a cartographic safety check, not a reconstruction of historical navigation.
- `scripts/browser_public_route_release_gate.py` enumerates actual public routes in desktop and simulated touch Chromium, compares visible/hit Leaflet coordinates and clipped SVG path, checks physical part midpoints (every edge for new/changed geometries), and uses actual pointer selection; also checks Drake's two seam sides and the restored Lancaster stroke. A route is not accepted based only on an event list, a synthetic DOM click or a static snapshot.
- The reusable workflow is called by **Atlas 48 Pages publication preflight** for PRs and **Publish historical atlas** before Pages upload. A failed, skipped or cancelled route gate blocks the publication check/build. Existing preflight checks still execute; no deployment is performed by the reusable workflow. Data-only edits and future batch files trigger existing data/** paths. The #834 frozen-main 28-route and calendar comparisons remain a branch-specific supplemental regression, not the permanent route inventory.
- The persistent legend and existing map settings/line-style explanation use the same brief distinction: a broken voyage line has a missing, unknown section of the same voyage; the drawn line is directional, not an observed ship track. No additional panel or style.

## Exact legacy exception policy
Immutable reference: main at `16e2c144477b36b9ee69f936acde0dc01654f82f`. The current candidate is NEVER adopted as a new automatic baseline.

Each old issue is recalculated from that fixed source snapshot with the pinned GSHHS version and unchanged original Natural Earth file (with the independently tested seam interpretation). The release checker permits an issue ONLY when:
1. the file path and route ID match the old row;
2. the complete route payload and its referenced source fingerprints match;
3. the displayed geometry matches the old row, not simply the same ID;
4. the same precise issue and measured intersection value already existed in that immutable row.

Each issue is printed as ROUTE_EXCEPTION_OR_GAP and written to `public-route-legacy-exceptions.json`, with file, route ID, exact fingerprint, source IDs, geometry, old and current overlap measurements, original evidence note and explicit reason. The fixed historical reference contains known old endpoint-only connections, missing separate travel-mode declarations, and Drake's original dated seam. They are not automatically treated as safe water corridors; the exact old evidence limitations are retained. Existing fourteen documented gap decisions and seven reviewed overlay summaries remain explicit in the #834 source fixture; their remaining gaps are individually recorded. The generated ledger is an audit artifact, not a permission to add any new exception. A change to the reference coastline requires independent review. No tolerance increase or prefix/batch whitelist.

## New/modified route contract
- New records must declare travel_mode (sea, land, river, mixed; mixed requires one mode per physical part), cite resolvable source IDs and provide an evidence note. A maritime kind cannot be declared land to evade sea checks.
- For an actual disconnected part, provide gap_notes, each with exact after_segment (zero-based), from/to coordinates, nonempty evidence-linked source_ids and reason visible in the dossier. A retained gap stays empty.
- A crossing of the international date line must explicitly declare crosses_antimeridian=true and seam_note, with actual continuous world-copy display. A raw jump across the world or missing explanation fails. Do not fill a missing section from geometry or endpoints.
- New sea/mixed sea edges must pass both coastline masks, with no legacy exception unless the entire old record, geometry and issue are exact. The machine cannot certify historical voyage evidence; editorial review of the sources remains necessary.
- The seven overlays are asserted against the reviewed fixture every time. New data-only PRs enter this release gate even if no JavaScript is edited.

## Negative controls
The same release checker must reject synthetic undocumented gaps, raw unannotated seam jumps, a France land-crossing sea line, and a modified legacy exception. A documented separate open-ocean gap is the positive control. In both actual browser viewports the test temporarily detaches the real hit coordinates, then the actual clipped SVG d; the same normal pair assertion must fail for each and pass after restoration. These are QA-only controls, not historic routes. No test-side geometry or DOM identity is fabricated to make an ordinary route pass.

## Acceptance
All generated inventory, exception ledger, actual public catalog and pointer-result files are preserved as Actions artifacts. Final green fixed-SHA evidence is required before release; screenshots and simulations are not production Pages or real mobile devices.
