# Public route browser scheduling — Editor141

Scope: only the existing `public-routes` job; names, permissions, pinned
dependencies, static inventory/coast audit, full original `run(browser,mobile)`
assertions, the separate long-route-reader job and canonical artifact names stay.
Each worker runs the original gate in a separate Python/Chromium process with
separate evidence output. Both must exit zero. Merge checks the actual current
catalog against both devices and static inventory, geometry-check counts,
per-route real pointer logs, source/fact evidence (including world-wrap and
restored click), reader copy, legend screenshots, negatives and boundary logs.
No fixed count of routes is used. The original canonical files are emitted in
desktop-then-touch order only after validation; raw worker logs and evidence
remain available in the existing artifact even when a worker fails.

Evidence: [fixed baseline full-scale A/B](https://github.com/1959124923wyz-sys/love-British-TV/actions/runs/48092001710/job/147567854930):
05b914d2886c803e1edd69a5a50ff78b007ee966, Playwright 1.51.0, same Ubuntu runner;
serial 759.1595 s, independent parallel 458.6000 s, 39.591% wall reduction.
Each device 235 catalog/pointer rows, 238 evidence rows; desktop copy 716,
touch copy 478. Exact per-route equivalence. Those counts describe only that run.

Migration: existing reusable-workflow callers keep the same job names and
default to parallel; no caller change, permissions change, deployment, or
automatic serial retry. The focused scheduler tests run before full browser QA.
A failed worker, missing/invalid artifact or mismatch is a failed job, not a
successful serial replacement.

Explicit rollback: in a deliberately reviewed caller, set
`with: { browser_mode: serial }` on the existing reusable-workflow call;
the very same job executes the original single-browser serial launcher, then
the same fail-closed evidence checks. On a prepared runner (same pinned tools,
static audit, HTTP server) run `python3 scripts/run_public_route_browser_gate.py
--mode serial`. The direct old command `python3
scripts/browser_public_route_release_gate.py` retains its original serial
default for diagnosis. To permanently revert, revert this candidate commit;
never auto-retry a failed parallel release or weaken a gate.
