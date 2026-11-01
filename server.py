"""
AtomicLithosphere — FastAPI server
Specimen CRUD, mineral/rock search, composition lookup.

Run:  python server.py
  or: uvicorn server:app --port 8800 --reload
"""
import json
import os
import secrets
import sqlite3
import uuid
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Header, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, field_validator

from formula_engine import parse_formula, molar_mass, elemental_wt_pct, oxide_wt_pct

DB_PATH = Path(__file__).parent / "data" / "atomiclithosphere.db"

app = FastAPI(
    title="AtomicLithosphere",
    version="0.1.0",
    description="Local-first mineral & rock intelligence API",
)

WRITE_TOKEN = os.getenv("ATOMIC_WRITE_TOKEN")
DEFAULT_CORS_ORIGINS = "http://localhost:8801,http://127.0.0.1:8801"
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv("ATOMIC_CORS_ORIGINS", DEFAULT_CORS_ORIGINS).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── DB helpers ───────────────────────────────────────────────

def uid(prefix: str = "") -> str:
    short = uuid.uuid4().hex[:12].upper()
    return f"{prefix}-{short}" if prefix else short


@contextmanager
def get_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
    finally:
        conn.close()


def row_to_dict(row: sqlite3.Row | None) -> dict | None:
    if row is None:
        return None
    d = dict(row)
    for k, v in d.items():
        if isinstance(v, str) and v.startswith(("[", "{")):
            try:
                d[k] = json.loads(v)
            except (json.JSONDecodeError, ValueError):
                pass
    return d


def rows_to_list(rows) -> list[dict]:
    return [row_to_dict(r) for r in rows]


# ── Pydantic models ─────────────────────────────────────────

class SpecimenCreate(BaseModel):
    label_name: str = Field(min_length=1, max_length=200)
    mineral_id: str | None = None
    rock_id: str | None = None
    locality_id: str | None = None
    collector: str | None = None
    acquisition_date: str | None = None
    mass_g: float | None = Field(default=None, ge=0)
    dimensions: str | None = None
    color: list[str] | None = None
    luster: str | None = None
    streak: str | None = None
    hardness_mohs: float | None = Field(default=None, ge=0, le=10)
    cleavage: str | None = None
    fracture: str | None = None
    density_g_cm3: float | None = Field(default=None, gt=0)
    uv_reaction: str | None = None
    magnetic: str | None = None
    acid_reaction: str | None = None
    confidence: float = Field(default=0.5, ge=0, le=1)
    associated_species: list[str] | None = None
    notes: str | None = None

    @field_validator("label_name")
    @classmethod
    def label_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("label_name must not be blank")
        return value


class SpecimenUpdate(BaseModel):
    label_name: str | None = Field(default=None, min_length=1, max_length=200)
    mineral_id: str | None = None
    rock_id: str | None = None
    locality_id: str | None = None
    collector: str | None = None
    acquisition_date: str | None = None
    mass_g: float | None = Field(default=None, ge=0)
    dimensions: str | None = None
    color: list[str] | None = None
    luster: str | None = None
    streak: str | None = None
    hardness_mohs: float | None = Field(default=None, ge=0, le=10)
    cleavage: str | None = None
    fracture: str | None = None
    density_g_cm3: float | None = Field(default=None, gt=0)
    uv_reaction: str | None = None
    magnetic: str | None = None
    acid_reaction: str | None = None
    confidence: float | None = Field(default=None, ge=0, le=1)
    associated_species: list[str] | None = None
    notes: str | None = None

    @field_validator("label_name")
    @classmethod
    def label_must_not_be_blank(cls, value: str | None) -> str | None:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("label_name must not be blank")
        return value


class FormulaRequest(BaseModel):
    formula: str = Field(min_length=1, max_length=200)


def require_write_access(
    request: Request,
    x_api_key: str | None = Header(default=None),
) -> None:
    """Protect mutations while keeping an explicit loopback development mode."""
    client_host = request.client.host if request.client else None
    is_loopback = client_host in {"127.0.0.1", "::1", "localhost"}
    if WRITE_TOKEN is None and is_loopback:
        return
    if WRITE_TOKEN is None:
        raise HTTPException(503, "Specimen writes are disabled until ATOMIC_WRITE_TOKEN is configured")
    if not x_api_key or not secrets.compare_digest(x_api_key, WRITE_TOKEN):
        raise HTTPException(401, "A valid X-API-Key is required for specimen writes")


def ensure_reference(conn: sqlite3.Connection, table: str, column: str, value: str | None) -> None:
    if value is None:
        return
    allowed = {"minerals": "mineral_id", "rocks": "rock_id", "localities": "locality_id"}
    if table not in allowed or column != allowed[table]:
        raise RuntimeError("Invalid reference configuration")
    if conn.execute(f"SELECT 1 FROM [{table}] WHERE [{column}] = ?", (value,)).fetchone() is None:
        labels = {"minerals": "Mineral", "rocks": "Rock", "localities": "Locality"}
        raise HTTPException(404, f"{labels[table]} {value} not found")


# ── Routes: Health ───────────────────────────────────────────

@app.get("/api/status")
def status():
    with get_db() as conn:
        counts = {}
        for table in ["minerals", "rocks", "specimens", "compositions", "localities"]:
            counts[table] = conn.execute(f"SELECT COUNT(*) FROM [{table}]").fetchone()[0]
    return {"status": "ok", "version": "0.1.0", "counts": counts}


# ── Routes: Minerals ─────────────────────────────────────────

@app.get("/api/minerals")
def list_minerals(
    q: str = Query(None, description="Search name or group"),
    system: str = Query(None, description="Filter by crystal system"),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
):
    with get_db() as conn:
        sql = "SELECT * FROM minerals WHERE 1=1"
        params: list[Any] = []
        if q:
            sql += " AND (name LIKE ? OR mineral_group LIKE ? OR ideal_formula LIKE ?)"
            like = f"%{q}%"
            params.extend([like, like, like])
        if system:
            sql += " AND crystal_system = ?"
            params.append(system)
        sql += " ORDER BY name LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        rows = conn.execute(sql, params).fetchall()
        return rows_to_list(rows)


@app.get("/api/minerals/{mineral_id}")
def get_mineral(mineral_id: str):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM minerals WHERE mineral_id = ?", (mineral_id,)).fetchone()
        if not row:
            raise HTTPException(404, f"Mineral {mineral_id} not found")
        result = row_to_dict(row)
        # Attach composition
        comp = conn.execute(
            "SELECT * FROM compositions WHERE parent_type='mineral' AND parent_id=?",
            (mineral_id,),
        ).fetchone()
        if comp:
            result["composition"] = row_to_dict(comp)
        return result


# ── Routes: Rocks ────────────────────────────────────────────

@app.get("/api/rocks")
def list_rocks(
    q: str = Query(None),
    category: str = Query(None, description="igneous|sedimentary|metamorphic"),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
):
    with get_db() as conn:
        sql = "SELECT * FROM rocks WHERE 1=1"
        params: list[Any] = []
        if q:
            sql += " AND (name LIKE ? OR subcategory LIKE ?)"
            like = f"%{q}%"
            params.extend([like, like])
        if category:
            sql += " AND category = ?"
            params.append(category)
        sql += " ORDER BY name LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        rows = conn.execute(sql, params).fetchall()
        return rows_to_list(rows)


@app.get("/api/rocks/{rock_id}")
def get_rock(rock_id: str):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM rocks WHERE rock_id = ?", (rock_id,)).fetchone()
        if not row:
            raise HTTPException(404, f"Rock {rock_id} not found")
        return row_to_dict(row)


# ── Routes: Specimens ────────────────────────────────────────

@app.get("/api/specimens")
def list_specimens(
    q: str = Query(None, description="Search label, notes"),
    mineral_id: str = Query(None),
    rock_id: str = Query(None),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
):
    with get_db() as conn:
        sql = "SELECT * FROM specimens WHERE 1=1"
        params: list[Any] = []
        if q:
            sql += " AND (label_name LIKE ? OR notes LIKE ?)"
            like = f"%{q}%"
            params.extend([like, like])
        if mineral_id:
            sql += " AND mineral_id = ?"
            params.append(mineral_id)
        if rock_id:
            sql += " AND rock_id = ?"
            params.append(rock_id)
        sql += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        rows = conn.execute(sql, params).fetchall()
        return rows_to_list(rows)


@app.get("/api/specimens/{specimen_id}")
def get_specimen(specimen_id: str):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM specimens WHERE specimen_id = ?", (specimen_id,)).fetchone()
        if not row:
            raise HTTPException(404, f"Specimen {specimen_id} not found")
        result = row_to_dict(row)
        # Attach composition if any
        comp = conn.execute(
            "SELECT * FROM compositions WHERE parent_type='specimen' AND parent_id=?",
            (specimen_id,),
        ).fetchone()
        if comp:
            result["composition"] = row_to_dict(comp)
        return result


@app.post("/api/specimens", status_code=201)
def create_specimen(body: SpecimenCreate, request: Request, x_api_key: str | None = Header(default=None)):
    sid = uid("SPEC")
    with get_db() as conn:
        require_write_access(request, x_api_key)
        ensure_reference(conn, "minerals", "mineral_id", body.mineral_id)
        ensure_reference(conn, "rocks", "rock_id", body.rock_id)
        ensure_reference(conn, "localities", "locality_id", body.locality_id)
        conn.execute("""
            INSERT INTO specimens
            (specimen_id, label_name, mineral_id, rock_id, locality_id,
             collector, acquisition_date, mass_g, dimensions,
             color, luster, streak, hardness_mohs, cleavage, fracture,
             density_g_cm3, uv_reaction, magnetic, acid_reaction,
             confidence, associated_species, notes)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            sid, body.label_name, body.mineral_id, body.rock_id, body.locality_id,
            body.collector, body.acquisition_date, body.mass_g, body.dimensions,
            json.dumps(body.color) if body.color else None,
            body.luster, body.streak, body.hardness_mohs, body.cleavage, body.fracture,
            body.density_g_cm3, body.uv_reaction, body.magnetic, body.acid_reaction,
            body.confidence,
            json.dumps(body.associated_species) if body.associated_species else None,
            body.notes,
        ))
        conn.commit()
    return {"specimen_id": sid}


@app.patch("/api/specimens/{specimen_id}")
def update_specimen(specimen_id: str, body: SpecimenUpdate, request: Request, x_api_key: str | None = Header(default=None)):
    updates = body.model_dump(exclude_none=True)
    if not updates:
        raise HTTPException(400, "No fields to update")

    # JSON-encode list fields
    for field in ("color", "associated_species"):
        if field in updates and isinstance(updates[field], list):
            updates[field] = json.dumps(updates[field])

    set_clause = ", ".join(f"{k} = ?" for k in updates)
    values = list(updates.values()) + [specimen_id]

    with get_db() as conn:
        require_write_access(request, x_api_key)
        ensure_reference(conn, "minerals", "mineral_id", updates.get("mineral_id"))
        ensure_reference(conn, "rocks", "rock_id", updates.get("rock_id"))
        ensure_reference(conn, "localities", "locality_id", updates.get("locality_id"))
        cur = conn.execute(
            f"UPDATE specimens SET {set_clause}, updated_at = datetime('now') WHERE specimen_id = ?",
            values,
        )
        if cur.rowcount == 0:
            raise HTTPException(404, f"Specimen {specimen_id} not found")
        conn.commit()
    return {"updated": specimen_id}


@app.delete("/api/specimens/{specimen_id}")
def delete_specimen(specimen_id: str, request: Request, x_api_key: str | None = Header(default=None)):
    with get_db() as conn:
        require_write_access(request, x_api_key)
        cur = conn.execute("DELETE FROM specimens WHERE specimen_id = ?", (specimen_id,))
        if cur.rowcount == 0:
            raise HTTPException(404, f"Specimen {specimen_id} not found")
        conn.commit()
    return {"deleted": specimen_id}


# ── Routes: Compositions ─────────────────────────────────────

@app.get("/api/compositions/{parent_type}/{parent_id}")
def get_compositions(parent_type: str, parent_id: str):
    if parent_type not in ("mineral", "rock", "specimen"):
        raise HTTPException(400, "parent_type must be mineral, rock, or specimen")
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM compositions WHERE parent_type = ? AND parent_id = ?",
            (parent_type, parent_id),
        ).fetchall()
        return rows_to_list(rows)


# ── Routes: Chemistry tools ──────────────────────────────────

@app.post("/api/chemistry/parse")
def parse_chemical_formula(body: FormulaRequest):
    comp = parse_formula(body.formula)
    if not comp:
        raise HTTPException(400, f"Could not parse formula: {body.formula}")
    mm = molar_mass(comp)
    return {
        "formula": body.formula,
        "elements": comp,
        "molar_mass": round(mm, 4),
        "wt_pct_element": elemental_wt_pct(comp),
        "wt_pct_oxide": oxide_wt_pct(comp),
    }


# ── Routes: Search (cross-entity) ───────────────────────────

@app.get("/api/search")
def global_search(
    q: str = Query(..., min_length=1, description="Search term"),
    limit: int = Query(20, ge=1, le=100),
):
    results: list[dict] = []
    like = f"%{q}%"

    with get_db() as conn:
        # Minerals
        for r in conn.execute(
            "SELECT mineral_id, name, ideal_formula, mineral_group FROM minerals "
            "WHERE name LIKE ? OR ideal_formula LIKE ? OR mineral_group LIKE ? LIMIT ?",
            (like, like, like, limit),
        ):
            results.append({"type": "mineral", "id": r[0], "name": r[1],
                            "formula": r[2], "group": r[3]})

        # Rocks
        for r in conn.execute(
            "SELECT rock_id, name, category, subcategory FROM rocks "
            "WHERE name LIKE ? OR category LIKE ? OR subcategory LIKE ? LIMIT ?",
            (like, like, like, limit),
        ):
            results.append({"type": "rock", "id": r[0], "name": r[1],
                            "category": r[2], "subcategory": r[3]})

        # Specimens
        for r in conn.execute(
            "SELECT specimen_id, label_name, mineral_id, rock_id FROM specimens "
            "WHERE label_name LIKE ? OR notes LIKE ? LIMIT ?",
            (like, like, limit),
        ):
            results.append({"type": "specimen", "id": r[0], "name": r[1],
                            "mineral_id": r[2], "rock_id": r[3]})

    return {"query": q, "count": len(results), "results": results}


# ── Routes: Vocabularies ─────────────────────────────────────

@app.get("/api/vocabularies")
def list_vocabularies():
    with get_db() as conn:
        sets = conn.execute("SELECT * FROM vocabulary_sets ORDER BY name").fetchall()
        result = []
        for s in sets:
            sd = row_to_dict(s)
            terms = conn.execute(
                "SELECT preferred_label FROM vocabulary_terms WHERE set_id = ? ORDER BY sort_order",
                (sd["set_id"],),
            ).fetchall()
            sd["terms"] = [t[0] for t in terms]
            result.append(sd)
        return result


# ── Static files (landing page) ──────────────────────────────

STATIC_DIR = Path(__file__).parent

@app.get("/")
@app.get("/index.html")
def serve_index():
    return FileResponse(STATIC_DIR / "index.html")

@app.get("/explore.html")
def serve_explore():
    return FileResponse(STATIC_DIR / "explore.html")


@app.get("/favicon.ico")
def serve_favicon():
    return FileResponse(STATIC_DIR / "assets" / "favicon.svg", media_type="image/svg+xml")


# Mount static for images etc.
if (STATIC_DIR / "img").exists():
    app.mount("/img", StaticFiles(directory=str(STATIC_DIR / "img")), name="images")

if (STATIC_DIR / "assets").exists():
    app.mount("/assets", StaticFiles(directory=str(STATIC_DIR / "assets")), name="assets")


# ── Main ─────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    print(f"AtomicLithosphere API → http://localhost:8801")
    print(f"  DB: {DB_PATH}")
    uvicorn.run(app, host="0.0.0.0", port=8801)
