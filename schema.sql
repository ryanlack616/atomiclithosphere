-- AtomicLithosphere — SQLite Schema v1
-- Local-first mineral/rock/specimen intelligence system
-- Generated 2026-04-15

PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

-- ════════════════════════════════════════════
-- CORE TABLES
-- ════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS localities (
    locality_id   TEXT PRIMARY KEY,
    name          TEXT NOT NULL,
    country       TEXT,
    region        TEXT,
    county        TEXT,
    district      TEXT,
    site          TEXT,
    subsite       TEXT,
    latitude      REAL,
    longitude     REAL,
    precision_level TEXT DEFAULT 'exact',  -- exact | region | country | masked
    host_lithology  TEXT,
    tectonic_setting TEXT,
    deposit_type    TEXT,
    formation_env   TEXT,
    notes         TEXT,
    created_at    TEXT DEFAULT (datetime('now')),
    updated_at    TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS minerals (
    mineral_id    TEXT PRIMARY KEY,
    name          TEXT NOT NULL UNIQUE,
    ideal_formula TEXT,
    mineral_group TEXT,
    crystal_system TEXT,
    space_group   TEXT,
    mohs_hardness_min REAL,
    mohs_hardness_max REAL,
    density_min   REAL,
    density_max   REAL,
    streak        TEXT,
    luster        TEXT,
    cleavage      TEXT,
    fracture      TEXT,
    habit         TEXT,
    color_range   TEXT,  -- JSON array
    diaphaneity   TEXT,
    tenacity      TEXT,
    magnetic      TEXT,
    fluorescence  TEXT,
    acid_reaction TEXT,
    environment   TEXT,
    common_assoc  TEXT,  -- JSON array
    hazards       TEXT,
    notes         TEXT,
    created_at    TEXT DEFAULT (datetime('now')),
    updated_at    TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS rocks (
    rock_id       TEXT PRIMARY KEY,
    name          TEXT NOT NULL UNIQUE,
    category      TEXT NOT NULL,  -- igneous | sedimentary | metamorphic
    subcategory   TEXT,
    typical_mineralogy TEXT,  -- JSON array
    texture       TEXT,
    grain_size    TEXT,
    formation_process TEXT,
    metamorphic_grade TEXT,
    depositional_env  TEXT,
    chemical_range    TEXT,
    related_types     TEXT,  -- JSON array
    notes         TEXT,
    created_at    TEXT DEFAULT (datetime('now')),
    updated_at    TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS specimens (
    specimen_id   TEXT PRIMARY KEY,
    label_name    TEXT NOT NULL,
    mineral_id    TEXT REFERENCES minerals(mineral_id),
    rock_id       TEXT REFERENCES rocks(rock_id),
    locality_id   TEXT REFERENCES localities(locality_id),
    collector     TEXT,
    acquisition_date TEXT,
    mass_g        REAL,
    dimensions    TEXT,
    color         TEXT,  -- JSON array
    luster        TEXT,
    streak        TEXT,
    hardness_mohs REAL,
    cleavage      TEXT,
    fracture      TEXT,
    density_g_cm3 REAL,
    uv_reaction   TEXT,
    magnetic      TEXT,
    acid_reaction TEXT,
    confidence    REAL DEFAULT 0.5,
    associated_species TEXT,  -- JSON array
    notes         TEXT,
    created_at    TEXT DEFAULT (datetime('now')),
    updated_at    TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS compositions (
    composition_id TEXT PRIMARY KEY,
    parent_type   TEXT NOT NULL,  -- specimen | mineral | rock
    parent_id     TEXT NOT NULL,
    source        TEXT,  -- ideal | measured | estimated
    formula_text  TEXT,
    normalized_formula TEXT,
    element_list  TEXT,  -- JSON
    oxide_list    TEXT,  -- JSON
    molar_mass    REAL,
    wt_pct_element TEXT,  -- JSON
    wt_pct_oxide   TEXT,  -- JSON
    oxidation_model TEXT,
    volatile_content TEXT,
    uncertainty   TEXT,
    created_at    TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS crystal_structures (
    structure_id  TEXT PRIMARY KEY,
    mineral_id    TEXT REFERENCES minerals(mineral_id),
    crystal_system TEXT,
    space_group   TEXT,
    a REAL, b REAL, c REAL,
    alpha REAL, beta REAL, gamma REAL,
    z_per_cell    INTEGER,
    atomic_sites  TEXT,  -- JSON
    occupancy     TEXT,  -- JSON
    coord_polyhedra TEXT,  -- JSON
    bond_distances  TEXT,  -- JSON
    cif_reference TEXT,
    quality       TEXT,
    temp_pressure TEXT,
    created_at    TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS images (
    image_id      TEXT PRIMARY KEY,
    specimen_id   TEXT REFERENCES specimens(specimen_id),
    mineral_id    TEXT REFERENCES minerals(mineral_id),
    rock_id       TEXT REFERENCES rocks(rock_id),
    file_path     TEXT NOT NULL,
    image_type    TEXT,  -- hand_sample | thin_section | sem | macro | render | reference
    lighting      TEXT,
    scale_present INTEGER DEFAULT 0,
    scale_bar_mm  REAL,
    camera_info   TEXT,
    copyright     TEXT,
    source        TEXT,
    content_hash  TEXT,
    parent_image_id TEXT REFERENCES images(image_id),
    derivative_type TEXT,
    capture_context TEXT,
    created_at    TEXT DEFAULT (datetime('now'))
);

-- ════════════════════════════════════════════
-- EVIDENCE & CLAIMS (V2 foundation)
-- ════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS evidence (
    evidence_id   TEXT PRIMARY KEY,
    evidence_type TEXT NOT NULL,  -- image | lab_result | citation | field_note | structure_ref
    source_type   TEXT,
    source_id     TEXT,
    created_by    TEXT,
    trust_score   REAL,
    notes         TEXT,
    created_at    TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS claims (
    claim_id      TEXT PRIMARY KEY,
    subject_type  TEXT NOT NULL,  -- specimen | mineral | rock | structure
    subject_id    TEXT NOT NULL,
    predicate     TEXT NOT NULL,  -- e.g. "hardness", "identified_as", "contains"
    object_value  TEXT,
    unit          TEXT,
    status        TEXT DEFAULT 'active',  -- active | superseded | retracted
    confidence    REAL,
    authored_by   TEXT,
    created_at    TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS claim_evidence (
    claim_id      TEXT NOT NULL REFERENCES claims(claim_id),
    evidence_id   TEXT NOT NULL REFERENCES evidence(evidence_id),
    PRIMARY KEY (claim_id, evidence_id)
);

CREATE TABLE IF NOT EXISTS identification_hypotheses (
    hypothesis_id TEXT PRIMARY KEY,
    specimen_id   TEXT NOT NULL REFERENCES specimens(specimen_id),
    target_type   TEXT NOT NULL,  -- mineral | rock | unknown
    target_id     TEXT,
    target_name   TEXT,
    confidence    REAL,
    basis_summary TEXT,
    status        TEXT DEFAULT 'proposed',  -- proposed | accepted | rejected | superseded
    created_by    TEXT,
    created_at    TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS hypothesis_evidence (
    hypothesis_id TEXT NOT NULL REFERENCES identification_hypotheses(hypothesis_id),
    evidence_id   TEXT NOT NULL REFERENCES evidence(evidence_id),
    PRIMARY KEY (hypothesis_id, evidence_id)
);

-- ════════════════════════════════════════════
-- CONTROLLED VOCABULARIES
-- ════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS vocabulary_sets (
    set_id        TEXT PRIMARY KEY,
    name          TEXT NOT NULL UNIQUE,
    description   TEXT,
    version       INTEGER DEFAULT 1,
    created_at    TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS vocabulary_terms (
    term_id       TEXT PRIMARY KEY,
    set_id        TEXT NOT NULL REFERENCES vocabulary_sets(set_id),
    preferred_label TEXT NOT NULL,
    definition    TEXT,
    synonyms      TEXT,  -- JSON array
    status        TEXT DEFAULT 'active',  -- active | deprecated
    sort_order    INTEGER DEFAULT 0,
    UNIQUE(set_id, preferred_label)
);

-- ════════════════════════════════════════════
-- MEASUREMENTS
-- ════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS measurements (
    measurement_id TEXT PRIMARY KEY,
    subject_type  TEXT NOT NULL,
    subject_id    TEXT NOT NULL,
    property_name TEXT NOT NULL,
    value         REAL,
    value_text    TEXT,  -- for non-numeric
    unit          TEXT,
    uncertainty   REAL,
    method        TEXT,
    instrument_id TEXT,
    operator      TEXT,
    measured_at   TEXT,
    notes         TEXT,
    created_at    TEXT DEFAULT (datetime('now'))
);

-- ════════════════════════════════════════════
-- EXTERNAL IDENTIFIERS
-- ════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS external_identifiers (
    external_id   TEXT PRIMARY KEY,
    subject_type  TEXT NOT NULL,
    subject_id    TEXT NOT NULL,
    authority     TEXT NOT NULL,  -- mindat | rruff | ima | cod | amcsd
    identifier    TEXT NOT NULL,
    url           TEXT,
    match_confidence REAL
);

-- ════════════════════════════════════════════
-- ASSEMBLAGES & COMPONENTS
-- ════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS assemblages (
    assemblage_id TEXT PRIMARY KEY,
    parent_type   TEXT NOT NULL,
    parent_id     TEXT NOT NULL,
    name          TEXT,
    formation_ctx TEXT,
    notes         TEXT,
    created_at    TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS assemblage_members (
    assemblage_id TEXT NOT NULL REFERENCES assemblages(assemblage_id),
    mineral_id    TEXT NOT NULL REFERENCES minerals(mineral_id),
    role          TEXT,  -- primary | accessory | secondary | vein | matrix
    abundance     TEXT,  -- major | minor | trace
    PRIMARY KEY (assemblage_id, mineral_id)
);

CREATE TABLE IF NOT EXISTS occurrence_components (
    component_id  TEXT PRIMARY KEY,
    specimen_id   TEXT NOT NULL REFERENCES specimens(specimen_id),
    component_type TEXT,  -- matrix | vein | inclusion | rind | nodule | host | overgrowth
    spatial_relation TEXT,
    description   TEXT,
    created_at    TEXT DEFAULT (datetime('now'))
);

-- ════════════════════════════════════════════
-- REFERENCES & TAGS
-- ════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS references_ (
    reference_id  TEXT PRIMARY KEY,
    ref_type      TEXT,  -- book | paper | website | dataset | personal
    title         TEXT NOT NULL,
    authors       TEXT,
    year          INTEGER,
    url           TEXT,
    doi           TEXT,
    notes         TEXT,
    created_at    TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS tags (
    tag_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_type  TEXT NOT NULL,
    subject_id    TEXT NOT NULL,
    tag           TEXT NOT NULL,
    UNIQUE(subject_type, subject_id, tag)
);

-- ════════════════════════════════════════════
-- JOIN TABLES
-- ════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS rock_minerals (
    rock_id       TEXT NOT NULL REFERENCES rocks(rock_id),
    mineral_id    TEXT NOT NULL REFERENCES minerals(mineral_id),
    role          TEXT,  -- essential | accessory | secondary
    PRIMARY KEY (rock_id, mineral_id)
);

CREATE TABLE IF NOT EXISTS mineral_associations (
    mineral_a     TEXT NOT NULL REFERENCES minerals(mineral_id),
    mineral_b     TEXT NOT NULL REFERENCES minerals(mineral_id),
    context       TEXT,
    PRIMARY KEY (mineral_a, mineral_b)
);

CREATE TABLE IF NOT EXISTS mineral_references (
    mineral_id    TEXT NOT NULL REFERENCES minerals(mineral_id),
    reference_id  TEXT NOT NULL REFERENCES references_(reference_id),
    PRIMARY KEY (mineral_id, reference_id)
);

CREATE TABLE IF NOT EXISTS specimen_tags (
    specimen_id   TEXT NOT NULL REFERENCES specimens(specimen_id),
    tag           TEXT NOT NULL,
    PRIMARY KEY (specimen_id, tag)
);

-- ════════════════════════════════════════════
-- VALIDATION
-- ════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS validation_rules (
    rule_id       TEXT PRIMARY KEY,
    scope         TEXT NOT NULL,
    rule_type     TEXT NOT NULL,  -- range | format | consistency | uniqueness
    expression    TEXT NOT NULL,
    severity      TEXT DEFAULT 'warning',  -- info | warning | error
    message       TEXT
);

CREATE TABLE IF NOT EXISTS validation_results (
    result_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    rule_id       TEXT NOT NULL REFERENCES validation_rules(rule_id),
    subject_type  TEXT NOT NULL,
    subject_id    TEXT NOT NULL,
    status        TEXT NOT NULL,  -- pass | fail
    details       TEXT,
    checked_at    TEXT DEFAULT (datetime('now'))
);

-- ════════════════════════════════════════════
-- INDEXES
-- ════════════════════════════════════════════

CREATE INDEX IF NOT EXISTS idx_specimens_locality ON specimens(locality_id);
CREATE INDEX IF NOT EXISTS idx_specimens_mineral ON specimens(mineral_id);
CREATE INDEX IF NOT EXISTS idx_specimens_date ON specimens(acquisition_date);
CREATE INDEX IF NOT EXISTS idx_minerals_name ON minerals(name);
CREATE INDEX IF NOT EXISTS idx_minerals_group ON minerals(mineral_group);
CREATE INDEX IF NOT EXISTS idx_rocks_name ON rocks(name);
CREATE INDEX IF NOT EXISTS idx_rocks_category ON rocks(category);
CREATE INDEX IF NOT EXISTS idx_compositions_parent ON compositions(parent_type, parent_id);
CREATE INDEX IF NOT EXISTS idx_structures_mineral ON crystal_structures(mineral_id);
CREATE INDEX IF NOT EXISTS idx_images_specimen ON images(specimen_id);
CREATE INDEX IF NOT EXISTS idx_images_hash ON images(content_hash);
CREATE INDEX IF NOT EXISTS idx_claims_subject ON claims(subject_type, subject_id);
CREATE INDEX IF NOT EXISTS idx_claims_predicate ON claims(predicate);
CREATE INDEX IF NOT EXISTS idx_hypotheses_specimen ON identification_hypotheses(specimen_id);
CREATE INDEX IF NOT EXISTS idx_measurements_subject ON measurements(subject_type, subject_id);
CREATE INDEX IF NOT EXISTS idx_ext_ids_authority ON external_identifiers(authority, identifier);
CREATE INDEX IF NOT EXISTS idx_vocab_terms_set ON vocabulary_terms(set_id);
CREATE INDEX IF NOT EXISTS idx_localities_country ON localities(country, region);
CREATE INDEX IF NOT EXISTS idx_tags_subject ON tags(subject_type, subject_id);
