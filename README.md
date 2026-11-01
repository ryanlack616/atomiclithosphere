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
C:\Python312\python.exe init_db.py            # Create DB + seed data
C:\Python312\python.exe populate_compositions.py  # Wire formulas → compositions
C:\Python312\python.exe server.py              # FastAPI on port 8801
```

Then open http://localhost:8801/

For local development, specimen writes are allowed from loopback without a
token. Production writes are protected by `ATOMIC_WRITE_TOKEN`:

```bash
export ATOMIC_WRITE_TOKEN='use-a-long-random-secret'
export ATOMIC_CORS_ORIGINS='https://atomiclithosphere.com'
python server.py
```

Enter the same token in the Specimens toolbar before adding or deleting data.
If `ATOMIC_WRITE_TOKEN` is not configured on a non-loopback deployment,
specimen writes remain disabled.

## Verification

```bash
python3 -m py_compile server.py formula_engine.py init_db.py populate_compositions.py
python3 -m unittest -v test_formula_engine.py
```

The explorer uses the current site origin for API requests, so local and HTTPS
deployments do not require separate frontend builds.

## API

`GET /api/status` · `GET /api/minerals` · `GET /api/rocks` · `GET /api/specimens` · `POST /api/specimens` · `PATCH /api/specimens/{id}` · `DELETE /api/specimens/{id}` · `POST /api/chemistry/parse` · `GET /api/search` · `GET /api/vocabularies` · `GET /api/compositions/{type}/{id}`

## Stack

Python 3.12, FastAPI, SQLite (WAL), IBM Plex Sans/Mono
