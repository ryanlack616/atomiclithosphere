# AtomicLithosphere Master Tasks

Last reviewed: 2026-11-01

This file is the implementation checklist for the site review. It covers the
FastAPI service, the static explorer, the seeded SQLite data, and deployment
operations.

## Priority Definitions

- **P0**: Security or data-loss risk. Must be fixed before public use.
- **P1**: Production feature is broken or produces materially wrong results.
- **P2**: Important correctness, responsive, accessibility, or maintainability issue.
- **P3**: Polish, documentation, or low-impact cleanup.

## P0: Public Write Surface

- [x] Require an API key for specimen writes when the service is not running on loopback.
- [x] Keep local development usable without a token on `127.0.0.1` and `localhost`.
- [x] Return an explicit `401`/`503` response instead of allowing anonymous production writes.
- [x] Validate mineral, rock, and locality references before database writes.
- [x] Add numeric and string constraints to specimen request models.
- [x] Document `ATOMIC_WRITE_TOKEN` and `ATOMIC_CORS_ORIGINS` deployment settings.
- [x] Choose GitHub Pages as the static-only production deployment.
- [x] Keep specimen CRUD available for local FastAPI development without requiring a production backend.
- [ ] Decide whether specimen editing should be restricted to authenticated application users rather than a shared operator token.

## P0: Untrusted Content

- [x] Escape API-backed specimen values before inserting them into explorer HTML.
- [x] Safely parse malformed JSON array fields from API responses.
- [x] Escape IDs and displayed values used in specimen actions and attributes.
- [ ] Add an automated browser test proving a specimen label such as `<img onerror=...>` is rendered as text.

## P1: Production Connectivity

- [x] Replace the hard-coded `http://localhost:8801` client URL with the current site origin.
- [x] Make production HTTPS and local HTTP use the same explorer code path.
- [x] Add a visible write-token field for operators using protected specimen writes.
- [x] Send `X-API-Key` on specimen create and delete requests when supplied.
- [ ] Enable GitHub Pages from the `master` branch and run a production static-site smoke test.

## P1: Chemistry Correctness

- [x] Parse both Unicode middle-dot and ASCII-dot hydration notation.
- [x] Correct the built-in `CaSO4.2H2O` preset result.
- [x] Correct frontend solid-solution parsing for formulas such as `(Mg,Fe)2SiO4`.
- [x] Match mineral oxide data by normalized formula as well as mineral name.
- [x] Add carbon dioxide and other missing reporting oxides where appropriate.
- [x] Normalize oxide weight percentages so a complete reporting result totals 100%.
- [x] Refresh the existing SQLite composition rows after changing the calculation engine.
- [x] Add regression tests for hydration, solid solutions, carbonates, magnetite, and invalid formulas.
- [ ] Document that oxide reporting uses an explicit oxidation/reporting model and is not a measured analysis.

## P2: Explorer Layout and Accessibility

- [x] Define `--border` and `--fg` theme aliases so gallery controls render consistently.
- [x] Prevent mineral/specimen cards and formulas from forcing horizontal overflow on narrow screens.
- [x] Make the mobile navigation shrink to a scrollable tab strip within the viewport.
- [x] Add keyboard activation and expanded state semantics to interactive cards.
- [x] Remove nested anchors from the Crystal Structures landing card.
- [x] Align the 3D gallery hint with the implemented hover behavior.
- [ ] Add automated accessibility checks for keyboard navigation and names/roles/states.

## P2: 3D and Seeded Data

- [x] Correct duplicate/overlapping Na/Cl coordinates in the Halite unit cell.
- [x] Add a favicon so normal page loads do not produce a 404.
- [ ] Validate all unit-cell atom counts and positions against the source structure data.
- [ ] Add provenance labels or references for simplified/demo unit-cell models.

## P3: API and Operations

- [x] Add API smoke coverage for status, formula parsing, specimen validation, and protected writes.
- [x] Update the README with the current counts, test commands, and write-token setup.
- [x] Keep temporary verification records out of the database after testing.
- [ ] Add CI for Python compilation, formula regression tests, and a headless browser smoke test.
- [ ] Add a production health check that verifies the explorer and API are served from the same origin.
- [ ] Add rate limiting and audit logging for specimen mutations.

## Verification Checklist

- [x] `python3 -m py_compile server.py formula_engine.py init_db.py populate_compositions.py`
- [x] Local API status returns 35 minerals, 12 rocks, 12 specimens, and 35 compositions.
- [x] Browser smoke test opens all explorer tabs without uncaught JavaScript exceptions.
- [x] Browser smoke test covers mobile width, filters, comparison, chemistry, specimens, and gallery.
- [x] Live write probe was removed after verification; specimen count remains 12.
- [ ] Re-run live production verification after GitHub Pages is enabled and DNS is pointed at Pages.
