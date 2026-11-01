"""
Populate compositions table from mineral ideal formulas.
Run after init_db.py: python populate_compositions.py
"""
import json
import sqlite3
import uuid
from pathlib import Path

# Reuse formula engine from same project
from formula_engine import parse_formula, molar_mass, elemental_wt_pct, oxide_wt_pct

DB_PATH = Path(__file__).parent / "data" / "atomiclithosphere.db"


def uid() -> str:
    return f"COMP-{uuid.uuid4().hex[:12].upper()}"


def populate(db_path: Path = DB_PATH):
    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA foreign_keys = ON")
    cur = conn.cursor()

    minerals = cur.execute(
        "SELECT mineral_id, name, ideal_formula FROM minerals WHERE ideal_formula IS NOT NULL"
    ).fetchall()

    inserted = 0
    updated = 0
    skipped = 0

    for mineral_id, name, formula in minerals:
        try:
            comp = parse_formula(formula)
            if not comp:
                print(f"  SKIP {name}: empty parse from '{formula}'")
                skipped += 1
                continue

            mm = molar_mass(comp)
            ewt = elemental_wt_pct(comp)
            owt = oxide_wt_pct(comp)

            payload = (
                formula,
                json.dumps(comp),
                json.dumps(list(owt.keys())) if owt else None,
                round(mm, 4),
                json.dumps(ewt),
                json.dumps(owt) if owt else None,
                mineral_id,
            )
            existing = cur.execute(
                "SELECT composition_id FROM compositions "
                "WHERE parent_type='mineral' AND parent_id=? AND source='ideal'",
                (mineral_id,),
            ).fetchone()
            if existing:
                cur.execute("""
                    UPDATE compositions
                    SET formula_text = ?, element_list = ?, oxide_list = ?,
                        molar_mass = ?, wt_pct_element = ?, wt_pct_oxide = ?
                    WHERE composition_id = ?
                """, payload[:-1] + (existing[0],))
                updated += 1
            else:
                cur.execute("""
                    INSERT INTO compositions
                    (composition_id, parent_type, parent_id, source, formula_text,
                     element_list, oxide_list, molar_mass, wt_pct_element, wt_pct_oxide)
                    VALUES (?, 'mineral', ?, 'ideal', ?, ?, ?, ?, ?, ?)
                """, (
                    uid(), mineral_id, formula,
                    json.dumps(comp),
                    json.dumps(list(owt.keys())) if owt else None,
                    round(mm, 4),
                    json.dumps(ewt),
                    json.dumps(owt) if owt else None,
                ))
                inserted += 1
            print(f"  ✓ {name:15s}  {formula:30s}  M={mm:.2f} g/mol  {len(comp)} elements")

        except Exception as e:
            print(f"  ERROR {name}: {e}")
            skipped += 1

    conn.commit()
    print(f"\nDone: {inserted} inserted, {updated} updated, {skipped} skipped.")

    # Verify
    total = cur.execute("SELECT COUNT(*) FROM compositions").fetchone()[0]
    print(f"Total compositions in DB: {total}")
    conn.close()


if __name__ == "__main__":
    populate()
