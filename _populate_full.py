"""
AtomicLithosphere — Full DB population script.

Syncs all 35 frontend minerals, crystal structures, paragenesis edges,
rock-mineral joins, and compositions into SQLite. Idempotent (INSERT OR IGNORE).

Run: python -X utf8 _populate_full.py

Steps:
  1. Sync 35 minerals from explore.html MINERALS → minerals table
  2. Populate compositions for any missing minerals
  3. Populate crystal_structures from CELL_DATA
  4. Populate mineral_associations from PARAGENESIS_EDGES
  5. Populate rock_minerals from ROCKS typical_mineralogy
  6. Populate external_identifiers (IMA numbers for known minerals)
  7. Populate references_ (canonical data sources)
"""
import json
import re
import sqlite3
import uuid
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "atomiclithosphere.db"
EXPLORE_PATH = Path(__file__).parent / "explore.html"

# ── Helpers ──────────────────────────────────────────────────

def uid(prefix: str = "") -> str:
    short = uuid.uuid4().hex[:12].upper()
    return f"{prefix}-{short}" if prefix else short


def extract_js_array(html: str, varname: str) -> str:
    """Extract a JS const array/object from HTML source. Returns the raw JS string."""
    pattern = rf'const\s+{varname}\s*=\s*'
    m = re.search(pattern, html)
    if not m:
        raise ValueError(f"Could not find 'const {varname}' in explore.html")
    start = m.end()
    # Find matching bracket
    open_char = html[start]
    close_char = ']' if open_char == '[' else '}'
    depth = 0
    i = start
    while i < len(html):
        ch = html[i]
        if ch == open_char:
            depth += 1
        elif ch == close_char:
            depth -= 1
            if depth == 0:
                return html[start:i + 1]
        elif ch in ('"', "'"):
            # Skip string literals
            quote = ch
            i += 1
            while i < len(html) and html[i] != quote:
                if html[i] == '\\':
                    i += 1
                i += 1
        i += 1
    raise ValueError(f"Unbalanced brackets for {varname}")


def js_to_json(js_str: str) -> str:
    """Convert JS object literal to valid JSON (handle comments, unquoted keys, single quotes, trailing commas)."""
    s = js_str
    # Strip JS single-line comments (but not inside strings)
    s = re.sub(r'//[^\n]*', '', s)
    # Replace single quotes with double quotes
    s = re.sub(r"'", '"', s)
    # Quote unquoted keys: word before colon
    s = re.sub(r'(?<=[{,\n])\s*(\w+)\s*:', r' "\1":', s)
    # Remove trailing commas before } or ]
    s = re.sub(r',\s*([}\]])', r'\1', s)
    return s


# ── Step 1: Sync minerals ───────────────────────────────────

def sync_minerals(conn: sqlite3.Connection, html: str):
    print("\n═══ Step 1: Sync minerals ═══")
    raw = extract_js_array(html, 'MINERALS')
    minerals = json.loads(raw)  # MINERALS is valid JSON
    cur = conn.cursor()

    inserted = 0
    updated = 0
    for m in minerals:
        existing = cur.execute(
            "SELECT mineral_id FROM minerals WHERE mineral_id = ?",
            (m['mineral_id'],)
        ).fetchone()

        color_json = json.dumps(m.get('color_range', []))

        if existing:
            # Update with latest data (formula, group, etc may have changed)
            cur.execute("""
                UPDATE minerals SET
                    ideal_formula = ?, mineral_group = ?, crystal_system = ?,
                    space_group = ?, mohs_hardness_min = ?, mohs_hardness_max = ?,
                    density_min = ?, density_max = ?, streak = ?, luster = ?,
                    cleavage = ?, fracture = ?, habit = ?, color_range = ?,
                    environment = ?, updated_at = datetime('now')
                WHERE mineral_id = ?
            """, (
                m.get('ideal_formula'), m.get('mineral_group'), m.get('crystal_system'),
                m.get('space_group'), m.get('mohs_hardness_min'), m.get('mohs_hardness_max'),
                m.get('density_min'), m.get('density_max'), m.get('streak'), m.get('luster'),
                m.get('cleavage'), m.get('fracture'), m.get('habit'), color_json,
                m.get('environment'), m['mineral_id'],
            ))
            updated += 1
        else:
            cur.execute("""
                INSERT INTO minerals
                (mineral_id, name, ideal_formula, mineral_group, crystal_system,
                 space_group, mohs_hardness_min, mohs_hardness_max,
                 density_min, density_max, streak, luster,
                 cleavage, fracture, habit, color_range, environment)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                m['mineral_id'], m['name'], m.get('ideal_formula'), m.get('mineral_group'),
                m.get('crystal_system'), m.get('space_group'),
                m.get('mohs_hardness_min'), m.get('mohs_hardness_max'),
                m.get('density_min'), m.get('density_max'),
                m.get('streak'), m.get('luster'),
                m.get('cleavage'), m.get('fracture'), m.get('habit'),
                color_json, m.get('environment'),
            ))
            inserted += 1

    conn.commit()
    total = cur.execute("SELECT COUNT(*) FROM minerals").fetchone()[0]
    print(f"  {inserted} inserted, {updated} updated. Total minerals: {total}")
    return minerals


# ── Step 2: Populate compositions ────────────────────────────

def populate_compositions(conn: sqlite3.Connection, minerals: list):
    print("\n═══ Step 2: Populate compositions ═══")
    cur = conn.cursor()
    inserted = 0
    skipped = 0

    for m in minerals:
        mid = m['mineral_id']
        comp = m.get('comp')
        if not comp:
            skipped += 1
            continue

        existing = cur.execute(
            "SELECT 1 FROM compositions WHERE parent_type='mineral' AND parent_id=? AND source='ideal'",
            (mid,)
        ).fetchone()
        if existing:
            skipped += 1
            continue

        formula = comp.get('formula_text', m.get('ideal_formula', ''))
        wt_elem = comp.get('wt_pct_element', {})
        wt_oxide = comp.get('wt_pct_oxide', {})
        mm = comp.get('molar_mass', 0)
        elem_list = json.dumps(list(wt_elem.keys())) if wt_elem else None
        oxide_list = json.dumps(list(wt_oxide.keys())) if wt_oxide else None

        cur.execute("""
            INSERT INTO compositions
            (composition_id, parent_type, parent_id, source, formula_text,
             element_list, oxide_list, molar_mass, wt_pct_element, wt_pct_oxide)
            VALUES (?, 'mineral', ?, 'ideal', ?, ?, ?, ?, ?, ?)
        """, (
            uid('COMP'), mid, formula,
            elem_list, oxide_list,
            round(mm, 4) if mm else None,
            json.dumps(wt_elem) if wt_elem else None,
            json.dumps(wt_oxide) if wt_oxide else None,
        ))
        inserted += 1
        print(f"  ✓ {m['name']:18s}  M={mm:.2f}")

    conn.commit()
    total = cur.execute("SELECT COUNT(*) FROM compositions").fetchone()[0]
    print(f"  {inserted} inserted, {skipped} skipped. Total compositions: {total}")


# ── Step 3: Populate crystal_structures from CELL_DATA ───────

def populate_crystal_structures(conn: sqlite3.Connection, html: str):
    print("\n═══ Step 3: Populate crystal_structures ═══")
    raw = extract_js_array(html, 'CELL_DATA')
    cleaned = js_to_json(raw)
    cell_data = json.loads(cleaned)
    cur = conn.cursor()

    # CELL_DATA key → mineral_id mapping (where they differ)
    CELL_KEY_MAP = {
        'MIN-AUGITE': 'MIN-PYROXENE-AUG',
        'MIN-ORTHOCLASE': 'MIN-FELDSPAR-ORTH',
    }

    # Map crystal system to default angles
    SYSTEM_DEFAULTS = {
        'cubic':        {'a': None, 'b': None, 'c': None, 'alpha': 90, 'beta': 90, 'gamma': 90},
        'tetragonal':   {'a': None, 'b': None, 'c': None, 'alpha': 90, 'beta': 90, 'gamma': 90},
        'orthorhombic': {'a': None, 'b': None, 'c': None, 'alpha': 90, 'beta': 90, 'gamma': 90},
        'hexagonal':    {'a': None, 'b': None, 'c': None, 'alpha': 90, 'beta': 90, 'gamma': 120},
        'trigonal':     {'a': None, 'b': None, 'c': None, 'alpha': 90, 'beta': 90, 'gamma': 120},
        'monoclinic':   {'a': None, 'b': None, 'c': None, 'alpha': 90, 'beta': None, 'gamma': 90},
        'triclinic':    {'a': None, 'b': None, 'c': None, 'alpha': None, 'beta': None, 'gamma': None},
    }

    inserted = 0
    skipped = 0

    for cell_key, data in cell_data.items():
        mineral_id = CELL_KEY_MAP.get(cell_key, cell_key)
        existing = cur.execute(
            "SELECT 1 FROM crystal_structures WHERE mineral_id = ?",
            (mineral_id,)
        ).fetchone()
        if existing:
            skipped += 1
            continue

        system = data.get('system', '')
        label = data.get('label', '')
        # Extract space group from label (after — )
        space_group = ''
        if '—' in label:
            parts = label.split('—')
            if len(parts) >= 2:
                sg_part = parts[1].strip()
                # Take up to first ( for name
                if '(' in sg_part:
                    space_group = sg_part[:sg_part.index('(')].strip()
                else:
                    space_group = sg_part.strip()

        atoms = data.get('atoms', [])
        # Convert atoms to JSON for atomic_sites
        atomic_sites = json.dumps(atoms)

        defaults = SYSTEM_DEFAULTS.get(system, {})
        a_val = data.get('a')  # This is the scene scale, not real cell param

        cur.execute("""
            INSERT INTO crystal_structures
            (structure_id, mineral_id, crystal_system, space_group,
             alpha, beta, gamma, atomic_sites, quality)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            uid('XTAL'), mineral_id, system, space_group,
            defaults.get('alpha'), defaults.get('beta'), defaults.get('gamma'),
            atomic_sites, 'visualization',
        ))
        inserted += 1
        n_atoms = len(atoms)
        elements = sorted(set(a['sym'] for a in atoms))
        print(f"  ✓ {mineral_id:25s}  {system:14s}  {n_atoms:2d} atoms  [{', '.join(elements)}]")

    conn.commit()
    total = cur.execute("SELECT COUNT(*) FROM crystal_structures").fetchone()[0]
    print(f"  {inserted} inserted, {skipped} skipped. Total structures: {total}")


# ── Step 4: Populate mineral_associations from PARAGENESIS ───

def populate_mineral_associations(conn: sqlite3.Connection, html: str):
    print("\n═══ Step 4: Populate mineral_associations ═══")
    raw = extract_js_array(html, 'PARAGENESIS_EDGES')
    cleaned = js_to_json(raw)
    edges = json.loads(cleaned)
    cur = conn.cursor()

    # PARAGENESIS_EDGES key → mineral_id mapping (where they differ)
    EDGE_KEY_MAP = {
        'MIN-AUGITE': 'MIN-PYROXENE-AUG',
        'MIN-ORTHOCLASE': 'MIN-FELDSPAR-ORTH',
    }

    inserted = 0
    skipped = 0

    for edge in edges:
        a = EDGE_KEY_MAP.get(edge['a'], edge['a'])
        b = EDGE_KEY_MAP.get(edge['b'], edge['b'])
        env = edge.get('env', '')

        # Normalize: always store alphabetically lower ID first
        if a > b:
            a, b = b, a

        existing = cur.execute(
            "SELECT 1 FROM mineral_associations WHERE mineral_a = ? AND mineral_b = ?",
            (a, b)
        ).fetchone()
        if existing:
            skipped += 1
            continue

        cur.execute(
            "INSERT INTO mineral_associations (mineral_a, mineral_b, context) VALUES (?, ?, ?)",
            (a, b, env)
        )
        inserted += 1

    conn.commit()
    total = cur.execute("SELECT COUNT(*) FROM mineral_associations").fetchone()[0]
    print(f"  {inserted} inserted, {skipped} skipped. Total associations: {total}")


# ── Step 5: Populate rock_minerals ───────────────────────────

# Map from common mineral names (as used in ROCKS typical_mineralogy) to mineral_ids
MINERAL_NAME_MAP = {
    'quartz':       'MIN-QUARTZ',
    'orthoclase':   'MIN-FELDSPAR-ORTH',
    'plagioclase':  'MIN-FELDSPAR-PLAG',
    'feldspar':     'MIN-FELDSPAR-ORTH',
    'augite':       'MIN-PYROXENE-AUG',
    'olivine':      'MIN-OLIVINE',
    'magnetite':    'MIN-MAGNETITE',
    'hornblende':   'MIN-HORNBLENDE',
    'biotite':      'MIN-BIOTITE',
    'muscovite':    'MIN-MUSCOVITE',
    'calcite':      'MIN-CALCITE',
    'dolomite':     'MIN-DOLOMITE',
    'garnet':       'MIN-GARNET-ALM',
    'chlorite':     'MIN-CHLORITE',
    'mica':         'MIN-MUSCOVITE',
    # Some rocks list generic names
    'clay minerals': None,  # Skip — no single mineral_id
    'aragonite':     None,  # Not in our 35
}


def populate_rock_minerals(conn: sqlite3.Connection, html: str):
    print("\n═══ Step 5: Populate rock_minerals ═══")
    raw = extract_js_array(html, 'ROCKS')
    rocks = json.loads(raw)
    cur = conn.cursor()

    inserted = 0
    skipped = 0
    unmapped = set()

    for rock in rocks:
        rock_id = rock['rock_id']
        mineralogy = rock.get('typical_mineralogy', [])

        for i, mname in enumerate(mineralogy):
            mname_lower = mname.lower().strip()
            mineral_id = MINERAL_NAME_MAP.get(mname_lower)

            if mineral_id is None:
                if mname_lower not in MINERAL_NAME_MAP:
                    unmapped.add(mname_lower)
                skipped += 1
                continue

            # First mineral = essential, rest = accessory
            role = 'essential' if i < 2 else 'accessory'

            existing = cur.execute(
                "SELECT 1 FROM rock_minerals WHERE rock_id = ? AND mineral_id = ?",
                (rock_id, mineral_id)
            ).fetchone()
            if existing:
                skipped += 1
                continue

            cur.execute(
                "INSERT INTO rock_minerals (rock_id, mineral_id, role) VALUES (?, ?, ?)",
                (rock_id, mineral_id, role)
            )
            inserted += 1

    conn.commit()
    total = cur.execute("SELECT COUNT(*) FROM rock_minerals").fetchone()[0]
    print(f"  {inserted} inserted, {skipped} skipped. Total rock_minerals: {total}")
    if unmapped:
        print(f"  ⚠ Unmapped mineral names: {', '.join(sorted(unmapped))}")


# ── Step 6: Populate external_identifiers (IMA numbers) ──────

IMA_NUMBERS = {
    'MIN-QUARTZ':         {'ima': '1962 s.p.', 'mindat': '3337', 'rruff': 'R040031'},
    'MIN-FELDSPAR-ORTH':  {'ima': '1823-001',  'mindat': '2920', 'rruff': 'R040055'},
    'MIN-FELDSPAR-PLAG':  {'ima': None,         'mindat': '3235', 'rruff': None},
    'MIN-OLIVINE':        {'ima': None,         'mindat': '2981', 'rruff': 'R040018'},
    'MIN-PYROXENE-AUG':   {'ima': None,         'mindat': '419',  'rruff': 'R060009'},
    'MIN-HORNBLENDE':     {'ima': None,         'mindat': '1893', 'rruff': None},
    'MIN-MUSCOVITE':      {'ima': '1998-065',  'mindat': '2815', 'rruff': 'R040104'},
    'MIN-BIOTITE':        {'ima': None,         'mindat': '677',  'rruff': None},
    'MIN-GARNET-ALM':     {'ima': '1842-002',  'mindat': '185',  'rruff': 'R040024'},
    'MIN-CALCITE':        {'ima': '1962 s.p.', 'mindat': '859',  'rruff': 'R040070'},
    'MIN-DOLOMITE':       {'ima': '1791-001',  'mindat': '1304', 'rruff': 'R040030'},
    'MIN-PYRITE':         {'ima': '1962 s.p.', 'mindat': '3314', 'rruff': 'R050190'},
    'MIN-MAGNETITE':      {'ima': '1962 s.p.', 'mindat': '2538', 'rruff': 'R061111'},
    'MIN-HEMATITE':       {'ima': '1962 s.p.', 'mindat': '1856', 'rruff': 'R040024'},
    'MIN-HALITE':         {'ima': '1962 s.p.', 'mindat': '1824', 'rruff': 'R040077'},
    'MIN-FLUORITE':       {'ima': '1962 s.p.', 'mindat': '1576', 'rruff': 'R050046'},
    'MIN-APATITE':        {'ima': None,         'mindat': '262',  'rruff': 'R050529'},
    'MIN-GYPSUM':         {'ima': '1962 s.p.', 'mindat': '1784', 'rruff': 'R040029'},
    'MIN-KAOLINITE':      {'ima': '1962 s.p.', 'mindat': '2156', 'rruff': 'R060019'},
    'MIN-TALC':           {'ima': '1962 s.p.', 'mindat': '3875', 'rruff': 'R040065'},
    'MIN-ZIRCON':         {'ima': '1962 s.p.', 'mindat': '4421', 'rruff': 'R060011'},
    'MIN-RUTILE':         {'ima': '1962 s.p.', 'mindat': '3486', 'rruff': 'R040049'},
    'MIN-CORUNDUM':       {'ima': '1962 s.p.', 'mindat': '1136', 'rruff': 'R040096'},
    'MIN-SPINEL':         {'ima': '1962 s.p.', 'mindat': '3729', 'rruff': 'R060076'},
    'MIN-BERYL':          {'ima': '1962 s.p.', 'mindat': '617',  'rruff': 'R050300'},
    'MIN-TOURMALINE':     {'ima': None,         'mindat': '3997', 'rruff': None},
    'MIN-TOPAZ':          {'ima': '1962 s.p.', 'mindat': '3996', 'rruff': 'R040107'},
    'MIN-GARNET-PYR':     {'ima': '1962 s.p.', 'mindat': '3324', 'rruff': 'R040025'},
    'MIN-EPIDOTE':        {'ima': '1801-001',  'mindat': '1389', 'rruff': 'R060052'},
    'MIN-WOLLASTONITE':   {'ima': '1962 s.p.', 'mindat': '4324', 'rruff': 'R040100'},
    'MIN-ENSTATITE':      {'ima': '1855-001',  'mindat': '1384', 'rruff': 'R040093'},
    'MIN-CHLORITE':       {'ima': None,         'mindat': '983',  'rruff': None},
    'MIN-ANHYDRITE':      {'ima': '1962 s.p.', 'mindat': '234',  'rruff': 'R040006'},
    'MIN-STAUROLITE':     {'ima': '1962 s.p.', 'mindat': '3753', 'rruff': 'R050508'},
    'MIN-CHRYSOTILE':     {'ima': '1962 s.p.', 'mindat': '1036', 'rruff': 'R060005'},
}


def populate_external_ids(conn: sqlite3.Connection):
    print("\n═══ Step 6: Populate external_identifiers ═══")
    cur = conn.cursor()
    inserted = 0
    skipped = 0

    for mineral_id, ids in IMA_NUMBERS.items():
        for authority, identifier in ids.items():
            if not identifier:
                continue

            ext_id = f"EXT-{mineral_id}-{authority}".upper()
            existing = cur.execute(
                "SELECT 1 FROM external_identifiers WHERE external_id = ?",
                (ext_id,)
            ).fetchone()
            if existing:
                skipped += 1
                continue

            # Build URL
            url = None
            if authority == 'mindat':
                url = f"https://www.mindat.org/min-{identifier}.html"
            elif authority == 'rruff':
                url = f"https://rruff.info/{identifier}"
            elif authority == 'ima':
                url = None  # No direct URL for IMA status

            cur.execute("""
                INSERT INTO external_identifiers
                (external_id, subject_type, subject_id, authority, identifier, url, match_confidence)
                VALUES (?, 'mineral', ?, ?, ?, ?, 1.0)
            """, (ext_id, mineral_id, authority, identifier, url))
            inserted += 1

    conn.commit()
    total = cur.execute("SELECT COUNT(*) FROM external_identifiers").fetchone()[0]
    print(f"  {inserted} inserted, {skipped} skipped. Total external_ids: {total}")


# ── Step 7: Populate references_ ─────────────────────────────

REFERENCE_SEEDS = [
    {
        'id': 'REF-DANA', 'type': 'book',
        'title': "Dana's New Mineralogy", 'authors': 'Richard V. Gaines et al.',
        'year': 1997, 'notes': 'Standard mineralogical reference, 8th edition',
    },
    {
        'id': 'REF-DEER-HOWIE', 'type': 'book',
        'title': 'Rock-Forming Minerals', 'authors': 'Deer, Howie, and Zussman',
        'year': 2013, 'notes': 'Definitive multi-volume series on rock-forming minerals',
    },
    {
        'id': 'REF-MINDAT', 'type': 'website',
        'title': 'Mindat.org', 'authors': 'Hudson Institute of Mineralogy',
        'year': 2026, 'url': 'https://www.mindat.org',
        'notes': 'Primary online mineral database and locality reference',
    },
    {
        'id': 'REF-RRUFF', 'type': 'dataset',
        'title': 'RRUFF Project', 'authors': 'University of Arizona',
        'year': 2026, 'url': 'https://rruff.info',
        'notes': 'Crystal structure, Raman, and chemistry data for minerals',
    },
    {
        'id': 'REF-IMA-CNMNC', 'type': 'dataset',
        'title': 'IMA List of Minerals', 'authors': 'IMA-CNMNC',
        'year': 2026, 'url': 'https://mineralogy-ima.org',
        'notes': 'Official list of IMA-approved mineral species',
    },
    {
        'id': 'REF-AMCSD', 'type': 'dataset',
        'title': 'American Mineralogist Crystal Structure Database',
        'authors': 'Mineralogical Society of America',
        'year': 2026, 'url': 'http://rruff.geo.arizona.edu/AMS/amcsd.php',
        'notes': 'Crystal structure data (CIF files) for published mineral structures',
    },
    {
        'id': 'REF-COD', 'type': 'dataset',
        'title': 'Crystallography Open Database',
        'authors': 'COD Consortium',
        'year': 2026, 'url': 'https://www.crystallography.net/cod/',
        'notes': 'Open-access collection of crystal structures',
    },
    {
        'id': 'REF-WEBMINERAL', 'type': 'website',
        'title': 'Webmineral', 'authors': 'David Barthelmy',
        'year': 2026, 'url': 'http://www.webmineral.com',
        'notes': 'Mineral physical properties and crystallography reference',
    },
    {
        'id': 'REF-HOM', 'type': 'book',
        'title': 'Handbook of Mineralogy',
        'authors': 'John W. Anthony, Richard A. Bideaux, Kenneth W. Bladh, Monte C. Nichols',
        'year': 2003, 'url': 'https://www.handbookofmineralogy.org',
        'notes': 'Comprehensive mineral reference, public domain PDFs available',
    },
]


def populate_references(conn: sqlite3.Connection):
    print("\n═══ Step 7: Populate references ═══")
    cur = conn.cursor()
    inserted = 0
    skipped = 0

    for ref in REFERENCE_SEEDS:
        existing = cur.execute(
            "SELECT 1 FROM references_ WHERE reference_id = ?",
            (ref['id'],)
        ).fetchone()
        if existing:
            skipped += 1
            continue

        cur.execute("""
            INSERT INTO references_
            (reference_id, ref_type, title, authors, year, url, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            ref['id'], ref.get('type'), ref['title'],
            ref.get('authors'), ref.get('year'),
            ref.get('url'), ref.get('notes'),
        ))
        inserted += 1

    conn.commit()
    total = cur.execute("SELECT COUNT(*) FROM references_").fetchone()[0]
    print(f"  {inserted} inserted, {skipped} skipped. Total references: {total}")


# ── Step 8: Populate mineral_references join table ────────────

def populate_mineral_references(conn: sqlite3.Connection):
    """Link minerals to references. Books/websites → all 35; RRUFF/IMA → only those with IDs."""
    print("\n═══ Step 8: Populate mineral_references ═══")
    cur = conn.cursor()

    all_mineral_ids = [r[0] for r in cur.execute("SELECT mineral_id FROM minerals ORDER BY mineral_id").fetchall()]

    # References that apply to every mineral (comprehensive books, websites, crystal DBs)
    universal_refs = ['REF-DANA', 'REF-DEER-HOWIE', 'REF-MINDAT', 'REF-AMCSD', 'REF-COD',
                      'REF-WEBMINERAL', 'REF-HOM']

    # RRUFF and IMA only for minerals that have those external IDs
    rruff_minerals = [r[0] for r in cur.execute(
        "SELECT DISTINCT subject_id FROM external_identifiers WHERE authority='rruff'"
    ).fetchall()]
    ima_minerals = [r[0] for r in cur.execute(
        "SELECT DISTINCT subject_id FROM external_identifiers WHERE authority='ima'"
    ).fetchall()]

    inserted = 0
    skipped = 0

    def _link(mineral_id, reference_id):
        nonlocal inserted, skipped
        existing = cur.execute(
            "SELECT 1 FROM mineral_references WHERE mineral_id = ? AND reference_id = ?",
            (mineral_id, reference_id)
        ).fetchone()
        if existing:
            skipped += 1
            return
        cur.execute(
            "INSERT INTO mineral_references (mineral_id, reference_id) VALUES (?, ?)",
            (mineral_id, reference_id)
        )
        inserted += 1

    for mid in all_mineral_ids:
        for ref_id in universal_refs:
            _link(mid, ref_id)

    for mid in rruff_minerals:
        _link(mid, 'REF-RRUFF')

    for mid in ima_minerals:
        _link(mid, 'REF-IMA-CNMNC')

    conn.commit()
    total = cur.execute("SELECT COUNT(*) FROM mineral_references").fetchone()[0]
    print(f"  {inserted} inserted, {skipped} skipped. Total mineral_references: {total}")


# ── Main ─────────────────────────────────────────────────────

def main():
    print(f"AtomicLithosphere — Full DB Population")
    print(f"DB:      {DB_PATH}")
    print(f"Source:  {EXPLORE_PATH}")

    if not DB_PATH.exists():
        print("ERROR: Database not found. Run init_db.py first.")
        return

    html = EXPLORE_PATH.read_text(encoding='utf-8')
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        minerals = sync_minerals(conn, html)
        populate_compositions(conn, minerals)
        populate_crystal_structures(conn, html)
        populate_mineral_associations(conn, html)
        populate_rock_minerals(conn, html)
        populate_external_ids(conn)
        populate_references(conn)
        populate_mineral_references(conn)

        # Final summary
        print("\n═══ Final DB State ═══")
        tables = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        ).fetchall()
        for (t,) in tables:
            count = conn.execute(f"SELECT COUNT(*) FROM [{t}]").fetchone()[0]
            if count > 0:
                print(f"  {t:30s} {count:>5d}")
    finally:
        conn.close()

    print("\nDone.")


if __name__ == "__main__":
    main()
