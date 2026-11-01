"""
AtomicLithosphere — Database initializer
Creates SQLite DB, applies schema, seeds reference data + vocabularies.
Run: python init_db.py
"""
import json
import sqlite3
import uuid
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "atomiclithosphere.db"
SCHEMA_PATH = Path(__file__).parent / "schema.sql"


def uid(prefix: str = "") -> str:
    short = uuid.uuid4().hex[:12].upper()
    return f"{prefix}-{short}" if prefix else short


def init_schema(conn: sqlite3.Connection):
    sql = SCHEMA_PATH.read_text(encoding="utf-8")
    conn.executescript(sql)
    print("  Schema applied.")


# ── Vocabulary seed ──────────────────────────────────────────

VOCAB_SEEDS: dict[str, list[str]] = {
    "luster": [
        "adamantine", "dull", "earthy", "greasy", "metallic",
        "pearly", "resinous", "silky", "submetallic", "vitreous", "waxy",
    ],
    "habit": [
        "acicular", "bladed", "blocky", "botryoidal", "columnar",
        "dendritic", "drusy", "fibrous", "foliated", "granular",
        "massive", "platy", "prismatic", "radiating", "reniform",
        "stalactitic", "tabular",
    ],
    "cleavage_quality": [
        "perfect", "good", "distinct", "indistinct", "poor", "none",
    ],
    "fracture_type": [
        "conchoidal", "uneven", "hackly", "splintery", "earthy", "subconchoidal",
    ],
    "diaphaneity": [
        "transparent", "translucent", "subtranslucent", "opaque",
    ],
    "tenacity": [
        "brittle", "ductile", "elastic", "flexible", "malleable", "sectile",
    ],
    "image_type": [
        "hand_sample", "thin_section", "sem", "macro", "micro",
        "render", "reference", "field",
    ],
    "measurement_method": [
        "visual_estimate", "hand_sample_test", "lab_instrument",
        "computed_from_formula", "imported_reference", "xrd", "raman",
        "xrf", "eds", "microprobe", "ftir",
    ],
    "formation_environment": [
        "pegmatite", "hydrothermal_vein", "skarn", "greisen",
        "magmatic", "volcanic", "plutonic", "sedimentary_chemical",
        "sedimentary_clastic", "evaporite", "metamorphic_regional",
        "metamorphic_contact", "weathering", "supergene", "biogenic",
        "alluvial", "aeolian",
    ],
    "crystal_system": [
        "triclinic", "monoclinic", "orthorhombic", "tetragonal",
        "trigonal", "hexagonal", "cubic", "amorphous",
    ],
    "rock_category": [
        "igneous", "sedimentary", "metamorphic",
    ],
    "confidence_scale": [
        "certain", "very_likely", "likely", "possible", "uncertain", "unknown",
    ],
    "license_type": [
        "public_domain", "cc0", "cc_by", "cc_by_sa", "cc_by_nc",
        "personal_use", "restricted", "unknown",
    ],
}


def seed_vocabularies(conn: sqlite3.Connection):
    cur = conn.cursor()
    count = 0
    for set_name, terms in VOCAB_SEEDS.items():
        set_id = f"VS-{set_name.upper()}"
        cur.execute(
            "INSERT OR IGNORE INTO vocabulary_sets (set_id, name) VALUES (?, ?)",
            (set_id, set_name),
        )
        for i, term in enumerate(terms):
            term_id = f"VT-{set_name.upper()}-{term.upper().replace(' ', '_')}"
            cur.execute(
                "INSERT OR IGNORE INTO vocabulary_terms (term_id, set_id, preferred_label, sort_order) VALUES (?, ?, ?, ?)",
                (term_id, set_id, term, i),
            )
            count += 1
    conn.commit()
    print(f"  {len(VOCAB_SEEDS)} vocabulary sets, {count} terms seeded.")


# ── Mineral reference seed ───────────────────────────────────

MINERAL_SEEDS = [
    {"id": "MIN-QUARTZ", "name": "Quartz", "formula": "SiO₂", "group": "Silicates — Tectosilicates",
     "system": "trigonal", "sg": "P3₁21", "h": (7.0, 7.0), "d": (2.65, 2.66),
     "streak": "white", "luster": "vitreous", "cleavage": "none", "fracture": "conchoidal",
     "habit": "prismatic", "color": ["colorless","white","purple","pink","gray","brown","black"],
     "env": "ubiquitous — igneous, metamorphic, sedimentary, hydrothermal"},
    {"id": "MIN-FELDSPAR-ORTH", "name": "Orthoclase", "formula": "KAlSi₃O₈", "group": "Silicates — Tectosilicates",
     "system": "monoclinic", "sg": "C2/m", "h": (6.0, 6.5), "d": (2.55, 2.63),
     "streak": "white", "luster": "vitreous", "cleavage": "perfect {001}, good {010}", "fracture": "uneven",
     "habit": "prismatic", "color": ["white","pink","gray","yellow"],
     "env": "igneous, metamorphic, pegmatite"},
    {"id": "MIN-FELDSPAR-PLAG", "name": "Plagioclase", "formula": "NaAlSi₃O₈ – CaAl₂Si₂O₈", "group": "Silicates — Tectosilicates",
     "system": "triclinic", "sg": "C1̄", "h": (6.0, 6.5), "d": (2.62, 2.76),
     "streak": "white", "luster": "vitreous", "cleavage": "perfect {001}, good {010}", "fracture": "uneven",
     "habit": "tabular", "color": ["white","gray","blue-gray","green"],
     "env": "igneous, metamorphic"},
    {"id": "MIN-OLIVINE", "name": "Olivine", "formula": "(Mg,Fe)₂SiO₄", "group": "Silicates — Nesosilicates",
     "system": "orthorhombic", "sg": "Pbnm", "h": (6.5, 7.0), "d": (3.22, 4.39),
     "streak": "colorless", "luster": "vitreous", "cleavage": "poor", "fracture": "conchoidal",
     "habit": "granular", "color": ["green","yellow-green","brown"],
     "env": "mafic igneous, mantle, meteorites"},
    {"id": "MIN-PYROXENE-AUG", "name": "Augite", "formula": "(Ca,Na)(Mg,Fe,Al)(Si,Al)₂O₆", "group": "Silicates — Inosilicates",
     "system": "monoclinic", "sg": "C2/c", "h": (5.0, 6.5), "d": (3.19, 3.56),
     "streak": "gray-green", "luster": "vitreous", "cleavage": "good {110} at ~87°", "fracture": "uneven",
     "habit": "prismatic", "color": ["black","dark green","brown"],
     "env": "mafic/intermediate igneous, metamorphic"},
    {"id": "MIN-HORNBLENDE", "name": "Hornblende", "formula": "Ca₂(Mg,Fe,Al)₅(Al,Si)₈O₂₂(OH)₂", "group": "Silicates — Inosilicates",
     "system": "monoclinic", "sg": "C2/m", "h": (5.0, 6.0), "d": (3.02, 3.45),
     "streak": "gray-white", "luster": "vitreous", "cleavage": "perfect {110} at 56°/124°", "fracture": "uneven",
     "habit": "prismatic", "color": ["dark green","black","brown"],
     "env": "intermediate igneous, metamorphic"},
    {"id": "MIN-MUSCOVITE", "name": "Muscovite", "formula": "KAl₂(AlSi₃O₁₀)(OH)₂", "group": "Silicates — Phyllosilicates",
     "system": "monoclinic", "sg": "C2/c", "h": (2.0, 2.5), "d": (2.76, 2.88),
     "streak": "white", "luster": "vitreous to pearly", "cleavage": "perfect {001}", "fracture": "—",
     "habit": "tabular, foliated", "color": ["colorless","silvery","pale green","brown"],
     "env": "felsic igneous, metamorphic, pegmatite"},
    {"id": "MIN-BIOTITE", "name": "Biotite", "formula": "K(Mg,Fe)₃(AlSi₃O₁₀)(OH)₂", "group": "Silicates — Phyllosilicates",
     "system": "monoclinic", "sg": "C2/m", "h": (2.5, 3.0), "d": (2.7, 3.3),
     "streak": "white", "luster": "vitreous to submetallic", "cleavage": "perfect {001}", "fracture": "—",
     "habit": "tabular, foliated", "color": ["black","dark brown","dark green"],
     "env": "igneous, metamorphic"},
    {"id": "MIN-GARNET-ALM", "name": "Almandine", "formula": "Fe₃Al₂(SiO₄)₃", "group": "Silicates — Nesosilicates",
     "system": "cubic", "sg": "Ia3̄d", "h": (7.0, 7.5), "d": (4.05, 4.32),
     "streak": "white", "luster": "vitreous", "cleavage": "none", "fracture": "conchoidal",
     "habit": "dodecahedral", "color": ["red","red-brown","black"],
     "env": "metamorphic, pegmatite"},
    {"id": "MIN-CALCITE", "name": "Calcite", "formula": "CaCO₃", "group": "Carbonates",
     "system": "trigonal", "sg": "R3̄c", "h": (3.0, 3.0), "d": (2.71, 2.71),
     "streak": "white", "luster": "vitreous", "cleavage": "perfect {101̄4}", "fracture": "conchoidal",
     "habit": "rhombohedral, prismatic, scalenohedral", "color": ["colorless","white","gray","yellow","orange","blue","green"],
     "env": "sedimentary, metamorphic, hydrothermal, biogenic"},
    {"id": "MIN-DOLOMITE", "name": "Dolomite", "formula": "CaMg(CO₃)₂", "group": "Carbonates",
     "system": "trigonal", "sg": "R3̄", "h": (3.5, 4.0), "d": (2.84, 2.86),
     "streak": "white", "luster": "vitreous to pearly", "cleavage": "perfect {101̄1}", "fracture": "subconchoidal",
     "habit": "rhombohedral", "color": ["white","gray","pink","colorless"],
     "env": "sedimentary, hydrothermal, diagenetic"},
    {"id": "MIN-PYRITE", "name": "Pyrite", "formula": "FeS₂", "group": "Sulfides",
     "system": "cubic", "sg": "Pa3̄", "h": (6.0, 6.5), "d": (5.01, 5.02),
     "streak": "greenish-black", "luster": "metallic", "cleavage": "indistinct", "fracture": "conchoidal",
     "habit": "cubic, pyritohedral", "color": ["brass-yellow"],
     "env": "hydrothermal, sedimentary, magmatic, metamorphic"},
    {"id": "MIN-MAGNETITE", "name": "Magnetite", "formula": "Fe₃O₄", "group": "Oxides — Spinels",
     "system": "cubic", "sg": "Fd3̄m", "h": (5.5, 6.5), "d": (5.17, 5.18),
     "streak": "black", "luster": "metallic to submetallic", "cleavage": "none", "fracture": "subconchoidal",
     "habit": "octahedral", "color": ["black"],
     "env": "igneous, metamorphic, sedimentary (detrital)"},
    {"id": "MIN-HEMATITE", "name": "Hematite", "formula": "Fe₂O₃", "group": "Oxides",
     "system": "trigonal", "sg": "R3̄c", "h": (5.0, 6.5), "d": (5.26, 5.26),
     "streak": "red-brown", "luster": "metallic to earthy", "cleavage": "none", "fracture": "subconchoidal",
     "habit": "tabular, botryoidal, massive", "color": ["steel-gray","black","red-brown"],
     "env": "sedimentary, hydrothermal, metamorphic, weathering"},
    {"id": "MIN-HALITE", "name": "Halite", "formula": "NaCl", "group": "Halides",
     "system": "cubic", "sg": "Fm3̄m", "h": (2.0, 2.5), "d": (2.16, 2.16),
     "streak": "white", "luster": "vitreous", "cleavage": "perfect {100}", "fracture": "conchoidal",
     "habit": "cubic", "color": ["colorless","white","blue","pink","yellow"],
     "env": "evaporite"},
    {"id": "MIN-FLUORITE", "name": "Fluorite", "formula": "CaF₂", "group": "Halides",
     "system": "cubic", "sg": "Fm3̄m", "h": (4.0, 4.0), "d": (3.13, 3.18),
     "streak": "white", "luster": "vitreous", "cleavage": "perfect {111} octahedral", "fracture": "conchoidal",
     "habit": "cubic, octahedral", "color": ["purple","green","blue","yellow","colorless","pink"],
     "env": "hydrothermal, pegmatite, sedimentary"},
    {"id": "MIN-APATITE", "name": "Apatite", "formula": "Ca₅(PO₄)₃(F,Cl,OH)", "group": "Phosphates",
     "system": "hexagonal", "sg": "P6₃/m", "h": (5.0, 5.0), "d": (3.16, 3.22),
     "streak": "white", "luster": "vitreous to subresinous", "cleavage": "poor", "fracture": "conchoidal",
     "habit": "prismatic, tabular", "color": ["green","blue","yellow","purple","colorless"],
     "env": "igneous, metamorphic, sedimentary"},
    {"id": "MIN-GYPSUM", "name": "Gypsum", "formula": "CaSO₄·2H₂O", "group": "Sulfates",
     "system": "monoclinic", "sg": "A2/a", "h": (2.0, 2.0), "d": (2.31, 2.33),
     "streak": "white", "luster": "vitreous to silky", "cleavage": "perfect {010}", "fracture": "conchoidal",
     "habit": "tabular, prismatic, fibrous", "color": ["colorless","white","gray","yellow"],
     "env": "evaporite, hydrothermal"},
    {"id": "MIN-KAOLINITE", "name": "Kaolinite", "formula": "Al₂Si₂O₅(OH)₄", "group": "Silicates — Phyllosilicates",
     "system": "triclinic", "sg": "C1", "h": (2.0, 2.5), "d": (2.60, 2.63),
     "streak": "white", "luster": "earthy to pearly", "cleavage": "perfect {001}", "fracture": "earthy",
     "habit": "massive, earthy", "color": ["white","gray","yellow","brown"],
     "env": "weathering of feldspars, hydrothermal, sedimentary"},
    {"id": "MIN-TALC", "name": "Talc", "formula": "Mg₃Si₄O₁₀(OH)₂", "group": "Silicates — Phyllosilicates",
     "system": "monoclinic", "sg": "C2/c", "h": (1.0, 1.0), "d": (2.58, 2.83),
     "streak": "white", "luster": "pearly to greasy", "cleavage": "perfect {001}", "fracture": "—",
     "habit": "foliated, massive", "color": ["white","green","gray"],
     "env": "metamorphic (ultramafic), hydrothermal"},
]

ROCK_SEEDS = [
    {"id": "ROCK-GRANITE", "name": "Granite", "cat": "igneous", "sub": "plutonic felsic",
     "minerals": ["quartz", "orthoclase", "plagioclase", "biotite", "muscovite"],
     "texture": "phaneritic", "grain": "coarse", "process": "slow cooling of felsic magma"},
    {"id": "ROCK-BASALT", "name": "Basalt", "cat": "igneous", "sub": "volcanic mafic",
     "minerals": ["plagioclase", "augite", "olivine", "magnetite"],
     "texture": "aphanitic", "grain": "fine", "process": "rapid cooling of mafic lava"},
    {"id": "ROCK-GABBRO", "name": "Gabbro", "cat": "igneous", "sub": "plutonic mafic",
     "minerals": ["plagioclase", "augite", "olivine", "magnetite"],
     "texture": "phaneritic", "grain": "coarse", "process": "slow cooling of mafic magma"},
    {"id": "ROCK-RHYOLITE", "name": "Rhyolite", "cat": "igneous", "sub": "volcanic felsic",
     "minerals": ["quartz", "orthoclase", "plagioclase", "biotite"],
     "texture": "aphanitic to porphyritic", "grain": "fine", "process": "rapid cooling of felsic lava"},
    {"id": "ROCK-SANDSTONE", "name": "Sandstone", "cat": "sedimentary", "sub": "clastic",
     "minerals": ["quartz", "feldspar", "mica"],
     "texture": "clastic", "grain": "medium (0.0625–2 mm)", "process": "lithification of sand"},
    {"id": "ROCK-LIMESTONE", "name": "Limestone", "cat": "sedimentary", "sub": "chemical/biogenic",
     "minerals": ["calcite", "aragonite"],
     "texture": "crystalline to bioclastic", "grain": "variable", "process": "biogenic or chemical precipitation of CaCO₃"},
    {"id": "ROCK-SHALE", "name": "Shale", "cat": "sedimentary", "sub": "clastic",
     "minerals": ["clay minerals", "quartz", "feldspar"],
     "texture": "fissile", "grain": "fine (<0.0625 mm)", "process": "compaction of mud/clay"},
    {"id": "ROCK-SLATE", "name": "Slate", "cat": "metamorphic", "sub": "low-grade",
     "minerals": ["clay minerals", "chlorite", "muscovite", "quartz"],
     "texture": "foliated, slaty cleavage", "grain": "very fine", "process": "low-grade metamorphism of shale"},
    {"id": "ROCK-SCHIST", "name": "Schist", "cat": "metamorphic", "sub": "medium-grade",
     "minerals": ["muscovite", "biotite", "garnet", "quartz"],
     "texture": "foliated, schistose", "grain": "medium-coarse", "process": "medium-grade regional metamorphism"},
    {"id": "ROCK-GNEISS", "name": "Gneiss", "cat": "metamorphic", "sub": "high-grade",
     "minerals": ["quartz", "feldspar", "biotite", "hornblende"],
     "texture": "foliated, gneissose banding", "grain": "coarse", "process": "high-grade regional metamorphism"},
    {"id": "ROCK-MARBLE", "name": "Marble", "cat": "metamorphic", "sub": "non-foliated",
     "minerals": ["calcite", "dolomite"],
     "texture": "non-foliated, granoblastic", "grain": "medium-coarse", "process": "metamorphism of limestone/dolostone"},
    {"id": "ROCK-QUARTZITE", "name": "Quartzite", "cat": "metamorphic", "sub": "non-foliated",
     "minerals": ["quartz"],
     "texture": "non-foliated, granoblastic", "grain": "medium", "process": "metamorphism of sandstone"},
]


def seed_minerals(conn: sqlite3.Connection):
    cur = conn.cursor()
    for m in MINERAL_SEEDS:
        cur.execute("""
            INSERT OR IGNORE INTO minerals
            (mineral_id, name, ideal_formula, mineral_group, crystal_system, space_group,
             mohs_hardness_min, mohs_hardness_max, density_min, density_max,
             streak, luster, cleavage, fracture, habit, color_range, environment)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            m["id"], m["name"], m["formula"], m["group"], m["system"], m["sg"],
            m["h"][0], m["h"][1], m["d"][0], m["d"][1],
            m["streak"], m["luster"], m["cleavage"], m["fracture"],
            m["habit"], json.dumps(m["color"]), m["env"],
        ))
    conn.commit()
    print(f"  {len(MINERAL_SEEDS)} mineral reference records seeded.")


def seed_rocks(conn: sqlite3.Connection):
    cur = conn.cursor()
    for r in ROCK_SEEDS:
        cur.execute("""
            INSERT OR IGNORE INTO rocks
            (rock_id, name, category, subcategory, typical_mineralogy,
             texture, grain_size, formation_process)
            VALUES (?,?,?,?,?,?,?,?)
        """, (
            r["id"], r["name"], r["cat"], r["sub"],
            json.dumps(r["minerals"]), r["texture"], r["grain"], r["process"],
        ))
    conn.commit()
    print(f"  {len(ROCK_SEEDS)} rock reference records seeded.")


# ── Main ─────────────────────────────────────────────────────

def main():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    print(f"Initializing AtomicLithosphere DB → {DB_PATH}")

    conn = sqlite3.connect(str(DB_PATH))
    init_schema(conn)
    seed_vocabularies(conn)
    seed_minerals(conn)
    seed_rocks(conn)

    # Quick stats
    cur = conn.cursor()
    tables = cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    ).fetchall()
    print(f"\n  {len(tables)} tables created.")
    for (t,) in tables:
        count = cur.execute(f"SELECT COUNT(*) FROM [{t}]").fetchone()[0]
        if count:
            print(f"    {t}: {count} rows")

    conn.close()
    print("\nDone. Database ready.")


if __name__ == "__main__":
    main()
