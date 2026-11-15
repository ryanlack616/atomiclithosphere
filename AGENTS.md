# AGENTS.md — atomiclithosphere

> Scaffolded from disk facts on 2026-11-15. UNVERIFIED means: written from the filesystem, not from understanding. Verify before trusting.

## Top level

```
.dockerignore .env .env.example .git .github .gitignore CNAME Dockerfile MASTER_TASKS.md PLAN.md README.md __pycache__ _add_minerals.py _check.py _check_state.py _data_export.json _deploy.ps1 _dns_acme.py _dns_fly.py _dump_specimens.py _populate_full.py _seed_specimens.py _tmp_check.py _verify_full.py assets atomiclithosphere_project_master.json atomiclithosphere_v2_additions.json brit-ency.png cutaway-earth.jpg data explore.html formula_engine.py index.html init_db.py lithosphere.png populate_compositions.py requirements.txt schema.sql server.py test_formula_engine.py
```

## Type (guessed from markers)

- Containerized

## From README.md (verbatim head)

```
# Atomic Lithosphere

A local-first platform for exploring rocks and minerals through images, chemistry, crystal structure, and atomic-scale data.

## What's built

- **28-table SQLite schema** — minerals, rocks, specimens, compositions, localities, crystal structures, vocab sets
- **35 minerals seeded** with full properties (formula, crystal system, hardness, luster, cleavage, etc.)
- **12 rocks seeded** (igneous, sedimentary, metamorphic) with textures and mineral associations
- **13 vocabulary sets** (111 terms) — crystal systems, luster types, cleavage patterns, etc.
- **Formula engine** — parses chemical formulas (parentheses, Unicode subscripts, hydration, solid solutions) → elements, molar mass, elemental wt%, oxide wt%
- **Composition pipeline** — auto-populates oxide/element compositions for all minerals from their ideal formulas
- **FastAPI server** — 14 REST endpoints: full specimen CRUD, mineral/rock search, chemistry parse, global search, vocab lookup
- **Landing page** — dark basalt palette, IBM Plex fonts, live API stats, feature cards, API endpoint grid

## Quick start

```powershell
cd atomiclithosphere
C:\Python312\python.exe init_db.py            # Create DB + se
```

## Recent commits (git log, verbatim)

```
edffff9 Use branch-based GitHub Pages deployment
a85d11d Deploy static site through GitHub Pages
007d869 Build AtomicLithosphere application repo
36ac51d Initial commit — atomiclithosphere.com GitHub Pages
```

## What agents should know

- **UNVERIFIED — verify by reading the code, not this file.**
- What this project is for: UNVERIFIED
- How to verify current state (tests/build): UNVERIFIED
- What NOT to touch: UNVERIFIED
- Working conventions (style, naming, tests): UNVERIFIED

## Red flags found on disk

- total size: 3.7M
- zero-byte files (excluding venv/node_modules): 0

Fill in the UNVERIFIED sections by reading the code. Do not treat this file as ground truth until they are gone.
