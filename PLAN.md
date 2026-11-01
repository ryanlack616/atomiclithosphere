# Atomic Lithosphere — Plan

## Vision

A local-first platform for exploring rocks and minerals through images, chemistry, crystal structure,
and atomic-scale data. Spans atomic bonding and crystal lattices up through minerals, melt behavior,
and lithospheric structure.

Domain: atomiclithosphere.com

---

## Version Map

| Version | Focus | Status |
|---------|-------|--------|
| v0.1 | Schema (28 tables) + seed data | ✅ shipped |
| v0.2 | Formula engine + composition pipeline | ✅ shipped |
| v0.3 | FastAPI server (14 endpoints) | ✅ shipped |
| v0.4 | Landing page + explore.html skeleton | ✅ shipped |
| v0.5 | Full 5-tab SPA, 35 minerals, 3D Gallery (all 7 crystal systems) | ✅ shipped Apr 15 2026 |
| v0.6 | 3D Gallery depth: bonds, polyhedra, supercell, atom interaction, metadata | planned |
| v0.7 | Minerals tab power: filters, compare, sort, ceramics bridge | planned |
| v0.8 | Chemistry Lab expansion: UMF, mineral mixer, reverse ID, ionic character | planned |
| v0.9 | New tabs: P-T stability diagram, paragenesis graph | planned |
| v1.0 | Deploy to atomiclithosphere.com + image upload + FTS5 search + QR labels | planned |
| v1.1 | Optical properties tab + localities map | planned |
| v1.2 | Crystal animations + planetary cross-section | planned |
| v1.3 | Ceramics deep integration (firing timelines, glaze batch calc) | planned |
| v2.0 | ML photo identification + optical key + Raman matcher | planned |

---

## Current State — v0.5 ✅

### Phase 1 — Foundation ✅

- [x] Schema — 28 tables (SQLite WAL mode, foreign keys ON)
- [x] Seed data — 35 minerals, 12 rocks, 13 vocab sets (111 terms)
- [x] Formula engine — parses chemical formulas: parentheses, Unicode subscripts, hydration dots, solid solutions
- [x] Composition pipeline — formula engine → `compositions` table (all 35 minerals populated)
- [x] FastAPI server — 14 endpoints, full specimen CRUD, search, chemistry parse (port 8801)
- [x] Landing page — basalt/feldspar/iron oxide palette, IBM Plex fonts, live API stats from `/api/status`
- [x] DB verification (`_check.py`)

### Phase 2 — explore.html SPA ✅

- [x] **Minerals tab** — 35 minerals, full property cards (formula, hardness, density, streak, luster,
      cleavage, fracture, habit, environment, crystal system badge), search by name/formula,
      filter by group (10 buttons), filter by crystal system (7 buttons)
- [x] **Rocks tab** — 12 rocks, filter by category (igneous/metamorphic/sedimentary),
      mineralogy lists on cards
- [x] **Specimens tab** — full CRUD (add/edit/delete modal), search, fields:
      label, mineral, collector, dimensions, mass, hardness, density, color, luster, streak,
      UV reaction, magnetic, acid reaction, confidence, notes/locality
- [x] **3D Gallery tab** — Three.js r176 unit cell viewer, 35 minerals, orbit controls,
      CPK atom colors + radii, crystal system wireframe frames (box for cubic/orthorhombic/
      tetragonal/monoclinic/triclinic, hex prism for hexagonal/trigonal), element legend,
      drag/scroll hint, `CELL_DATA` with atom fractional coordinates embedded inline
- [x] **Chemistry Lab tab** — formula parser → elements wt%, oxide wt%, molar mass, preset chips
- [x] Badge CSS for all 7 crystal systems including tetragonal (added v0.5)
- [x] `_add_minerals.py` — bulk mineral insertion script (15 minerals added Apr 2026)

### Minerals in v0.5 (35 total)

| Group | Minerals |
|-------|----------|
| Silicates — Tectosilicates | Quartz, Orthoclase, Plagioclase |
| Silicates — Phyllosilicates | Kaolinite, Muscovite, Biotite, Talc, Chlorite, Chrysotile |
| Silicates — Nesosilicates | Almandine, Olivine, Pyrope, Topaz, Staurolite, Zircon |
| Silicates — Cyclosilicates | Beryl, Tourmaline |
| Silicates — Inosilicates | Augite, Hornblende, Wollastonite, Enstatite |
| Silicates — Sorosilicates | Epidote |
| Carbonates | Calcite, Dolomite |
| Oxides | Hematite, Magnetite, Corundum, Rutile, Spinel |
| Sulfates | Gypsum, Anhydrite |
| Sulfides | Pyrite |
| Halides | Halite, Fluorite |
| Phosphates | Apatite |

---

## v0.6 — 3D Gallery Depth

### v0.6a — Bond rendering (sticks)

**Why**: Bare atom spheres give no structural intuition. Bonds show connectivity —
tetrahedra, octahedra, chains — the actual chemistry. Ball+stick is the standard
representation in every mineralogy textbook.

**Algorithm**:
1. For each pair of atoms (i, j) in `CELL_DATA[id].atoms`:
   - Approximate Cartesian distance using fractional coords × `size` scale factor
   - Look up `BOND_CUTOFF[elemI+'-'+elemJ]`, fallback to `BOND_CUTOFF_DEFAULT = 2.4`
   - If `d < cutoff` → add bond to adjacency list
2. Render each bond as `THREE.CylinderGeometry(0.04, 0.04, d, 8)` rotated to align with atom-pair vector
3. Color: midpoint interpolation of CPK colors of both endpoint atoms

**Bond cutoffs** (Å, add as `const BOND_CUTOFF` in explore.html):
```js
const BOND_CUTOFF = {
  'Si-O':1.9, 'Al-O':2.0, 'Ti-O':2.2, 'Fe-O':2.3, 'Mg-O':2.2,
  'Ca-O':2.6, 'Na-O':2.6, 'K-O':3.0,  'Na-Cl':3.2,'Ca-F':2.8,
  'Zr-O':2.4, 'Be-O':1.8, 'B-O':1.5,  'P-O':1.7,  'C-O':1.3,
  'S-O':1.6,  'Fe-S':2.3, 'Fe-Fe':2.6,'Ca-S':2.9,
};
const BOND_CUTOFF_DEFAULT = 2.4;
```

**UI toggle** (add below `#gallery3d` canvas):
```
[● Balls]  [●─● Ball+Stick]  [─ Sticks]
```
State in `let galleryBondMode = 'ball-stick'`. Default Ball+Stick.
Re-renders scene on toggle (call existing `renderMineral3d(id)` which already rebuilds the group).

**New function**: `buildBonds(THREE, group, atoms, size, mode)` — add after `buildUnitCellFrame` (~line 2159).

---

### v0.6b — Polyhedral mode

**Why**: How mineralogists actually think about silicate structures. SiO₄ tetrahedra
corner-sharing vs edge-sharing explains cleavage planes, hardness, and solubility far
better than a ball arrangement. Corundum's AlO₆ octahedra explain hardness 9.

**Algorithm**:
1. Build bond graph from v0.6a
2. Identify "cation" atoms (not O/F/Cl/S) with ≥ 3 bonded anions
3. For each qualifying cation: collect bonded anion positions → `THREE.ConvexGeometry`
   (already used in ceramictransitions.com — import pattern confirmed working)
4. Render as `MeshPhongMaterial({ transparent: true, opacity: 0.35, side: THREE.DoubleSide })`
5. Add wireframe edges: `new THREE.EdgesGeometry(convex)` + `LineSegments`

**Polyhedron colors by central cation**:
```js
const POLY_COLOR = {
  Si:0xf0c040, Al:0x9060c0, Ti:0x4090e0, Fe:0xe06020,
  Mg:0x50c060, Ca:0x808080, Zr:0x40d0d0, Be:0xc0d080, B:0xff8080,
};
```

**Second toggle strip**:
```
[○ Atoms]  [◇ Polyhedra]  [●◇ Both]
```
State in `let galleryPolyMode = 'atoms'`. Dependency: requires v0.6a bond graph to be built first.

**Notable results by mineral**:
- Quartz → SiO₄ tetrahedra helical chain (clear spiral in 2×2×2)
- Corundum → AlO₆ octahedra face-sharing pairs
- Beryl → Si₆O₁₈ rings (6 tetrahedra, beautiful hexagonal ring visible)
- Halite → NaCl₆ and ClNa₆ octahedra (cubic packing)
- Tourmaline → mixed SiO₄ + BO₃ triangles + AlO₆

---

### v0.6c — Supercell 2×2×2

**Why**: A single unit cell for framework silicates (feldspar, quartz) looks isolated.
2×2×2 shows the full 3D network — Si-O-Si bridge chains in pyroxene, the hexagonal ring
in beryl, the 3D interlocking network in orthoclase.

**Algorithm**: For each `[dx, dy, dz]` offset in `[0,1]³` (8 combos):
- Clone all atom positions: `pos_new = pos_orig + dx*size + dy*size + dz*size`
  (simplified: assumes cubic-ish unit cell; good enough for visualization)
- Clone all bonds with matching offset
- Add offset clone to scene group

**Camera adjustment**: When supercell active, `camera.position.z = size * 3.8`
(vs. normal `size * 2.5`). OrbitControls target stays at origin.

**UI**: Checkbox-style button `[ ] 2×2×2 supercell` — add to gallery toolbar.
State `let gallerySupercell = false`. Toggle rebuilds scene.

**Performance**: Max CELL_DATA atoms ≈ 18 × 8 = 144 atoms. Fine for WebGL.

---

### v0.6d — Atom interaction (hover + click)

**Why**: Turns a pretty rendering into an educational tool. Click = instant reference
card for that specific atom site.

**Implementation**:
1. `THREE.Raycaster` + `mousemove` listener on `#gallery3d` canvas
2. Store array `atomMeshes[]` in scene — one entry per atom sphere, with `userData = { elem, pos, idx }`
3. **Hover**: set `mesh.material.emissive.setHex(0x333333)` on nearest intersect, clear others; cursor: pointer
4. **Click**: show `#atomPopup` absolutely positioned div at mouse coords

**Atom data table** (add as `const ATOM_DATA` in explore.html):
```js
const ATOM_DATA = {
  O:  {Z: 8,  name:'Oxygen',     ox:'-2',    cn:4,  r:1.40, en:3.44},
  Si: {Z:14,  name:'Silicon',    ox:'+4',    cn:4,  r:0.26, en:1.90},
  Al: {Z:13,  name:'Aluminum',   ox:'+3',    cn:6,  r:0.535,en:1.61},
  Fe: {Z:26,  name:'Iron',       ox:'+2/+3', cn:6,  r:0.645,en:1.83},
  Ca: {Z:20,  name:'Calcium',    ox:'+2',    cn:8,  r:1.00, en:1.00},
  Mg: {Z:12,  name:'Magnesium',  ox:'+2',    cn:6,  r:0.72, en:1.31},
  Na: {Z:11,  name:'Sodium',     ox:'+1',    cn:6,  r:1.02, en:0.93},
  K:  {Z:19,  name:'Potassium',  ox:'+1',    cn:12, r:1.38, en:0.82},
  Ti: {Z:22,  name:'Titanium',   ox:'+4',    cn:6,  r:0.605,en:1.54},
  Zr: {Z:40,  name:'Zirconium',  ox:'+4',    cn:8,  r:0.84, en:1.33},
  Be: {Z:4,   name:'Beryllium',  ox:'+2',    cn:4,  r:0.27, en:1.57},
  Mn: {Z:25,  name:'Manganese',  ox:'+2',    cn:6,  r:0.83, en:1.55},
  F:  {Z:9,   name:'Fluorine',   ox:'-1',    cn:4,  r:1.33, en:3.98},
  Cl: {Z:17,  name:'Chlorine',   ox:'-1',    cn:6,  r:1.81, en:3.16},
  S:  {Z:16,  name:'Sulfur',     ox:'-2',    cn:6,  r:1.84, en:2.58},
  B:  {Z:5,   name:'Boron',      ox:'+3',    cn:3,  r:0.11, en:2.04},
  C:  {Z:6,   name:'Carbon',     ox:'+4',    cn:3,  r:0.15, en:2.55},
  P:  {Z:15,  name:'Phosphorus', ox:'+5',    cn:4,  r:0.38, en:2.19},
};
```

**Popup layout**:
```
┌─────────────────────────┐
│  Si  Silicon             │
│  Z = 14  •  ox: +4       │
│  Ionic radius:  0.26 Å   │
│  Coordination: 4 (tet.)  │
│  Electronegativity: 1.90 │
│  ██ CPK: #a0a0a0         │
└─────────────────────────┘
```
Close on any click outside popup. ESC key closes.

---

### v0.6e — Structure metadata panel

**Why**: The 3D viewer currently has no crystallographic numbers. Lattice parameters,
density, and a link to AMCSD make it a real reference tool.

**Data**: Extend each `CELL_DATA` entry with a `lattice` object:
```js
'MIN-HALITE': {
  lattice: { a:5.64, b:5.64, c:5.64, alpha:90, beta:90, gamma:90, Z:4 },
  atoms: [...]
}
```
(Add lattice data for all 35 minerals — values from AMCSD/literature.)

**Calculated density**: `ρ = (Z × M) / (Nₐ × V)` where `V = a·b·c · sin(β) · ...` Å³ → cm³.
Formula simplified to cubic: `ρ = Z × M / (6.022e23 × a³ × 1e-24)`.

**Panel HTML** (collapsible, below `#gallery3d`):
```
Halite — NaCl                             [AMCSD ↗]
Crystal system: Cubic  •  Space group: Fm3̄m
a = 5.64 Å    b = 5.64 Å    c = 5.64 Å
α = 90°       β = 90°        γ = 90°
Z = 4  •  ρ_calc = 2.16 g/cm³
Sites: Na⁺ (CN=6, r=1.02Å) · Cl⁻ (CN=6, r=1.81Å)
```

**AMCSD link**: `https://rruff.geo.arizona.edu/AMS/result.php?mineral={name}`

---

### v0.6f — Utility

- **Auto-rotate**: `mesh.rotation.y += 0.005 × clock.getDelta()` when `galleryAutoRotate = true`.
  Button `⟳ Rotate` in toolbar — toggles. Pauses on mousedown (orbit drag takes priority).
- **Screenshot**: `renderer.render(scene, camera)` → `canvas.toDataURL('image/png')` →
  `<a download="mineral-name.png">` programmatic click. Button `📷 PNG`.
- **Fullscreen**: `document.getElementById('gallery3d').requestFullscreen()`. Button `⛶`.
  Handle `fullscreenchange` event to resize renderer.
- **Reset camera**: Sets `camera.position.set(0, 0, size * 2.5)` and `controls.target.set(0,0,0)`.
  Button `↺` in toolbar.

---

## v0.7 — Minerals Tab Power Features

### v0.7a — Advanced filters

**Hardness range slider** (dual-thumb):
- Two overlapping `<input type="range" min="1" max="10" step="0.5">` with z-index swap on drag
- OR: `noUiSlider` CDN (12KB, no dependencies) — cleaner UX
- Display: `Mohs: 3.5 – 7.0` live as dragged
- Filter: `m.mohs_hardness_min >= lo && m.mohs_hardness_max <= hi`

**Density range slider**: same dual-thumb pattern, range 1.0 – 8.0 g/cm³.

**"Contains element" multi-select**:
- On page load: build `elementSet` from all `comp.wt_pct_element` keys across MINERALS
- Render as pill buttons (reuse `.gt-btn` style from existing group filter)
- Show count badge: `Fe (23)` = 23 minerals contain iron
- Filter logic: all selected elements must be present in mineral's element set
- Elements to expose: O, Si, Al, Fe, Ca, Mg, Na, K, Ti, Mn, F, Cl, S, C, P, Zr, Be, B (18 elements)

**Luster dropdown**: `<select>` populated dynamically from unique `luster` values in MINERALS array.
Sorted alphabetically. "Any luster" default option.

**Filter persistence**: Encode active filters in URL hash:
`#minerals?hardness=3-7&elem=Fe,Al&system=monoclinic`
On load, parse hash → restore filter state. Enables sharing filtered views.

**"Clear all filters" button**: appears only when any filter is active. Resets all to default.

---

### v0.7b — Mineral compare mode

**UI flow**:
1. On card hover: `[ Compare ]` checkbox appears (top-right corner of card)
2. Select 1st mineral → checkbox turns amber, counter badge `Compare: 1/2` appears in header
3. Select 2nd mineral → comparison drawer slides up from bottom (CSS `transform: translateY`)
4. Drawer shows side-by-side diff table + radar chart

**Diff table** (highlight in amber where values diverge):
```
Property          Quartz              Feldspar
Formula           SiO₂                KAlSi₃O₈
Hardness          7                   6 – 6.5         ◀
Density           2.65                2.55 – 2.63     ◀
Crystal system    trigonal            monoclinic      ◀
Luster            vitreous            vitreous
Cleavage          none             ◀  perfect {001}
SiO₂ wt%          100%                64.8%           ◀
Al₂O₃ wt%         0%               ◀  18.3%
```

**Radar chart** (Canvas 2D, 200×200, 6 axes):
- Hardness (1–10 normalized)
- Density (1–8 normalized)
- SiO₂ wt% (0–100)
- Al₂O₃ wt% (0–60)
- Total Fe (as FeO wt%, 0–50)
- MgO wt% (0–50)
Two polygons in `--accent` and `--accent-secondary` with 30% opacity fill.

**Swap button**: `⇄` swaps which mineral is "left" vs "right".
**Dismiss**: `✕` in drawer corner, or click either card's checkbox again.

---

### v0.7c — Sort & discover

**Sort bar** (above mineral grid, right side):
```
Sort: [ A→Z ▾ ] [ Hardness ▾ ] [ Density ▾ ] [ Molar mass ▾ ]
```
Active sort button highlighted. Secondary sort: A→Z as tiebreaker.
State in `let sortKey = 'name', sortDir = 1`. Click same key → toggle direction (▾/▴).

**"Related minerals" section** on each card (collapsed, expand chevron `›`):
- Same crystal system: filter MINERALS by `crystal_system === this.crystal_system`
- Same mineral group (prefix match on `mineral_group`, e.g. "Silicates" matches all silicate subtypes)
- Same dominant cation (first non-oxygen element by wt% in `comp.wt_pct_element`)
- Render as horizontal scroll row of mini-pills: `Biotite · Muscovite · Talc · Chlorite →`
- Click pill → scroll to that mineral's card (or open it)

**"Where found together"** hint: one-line text under environment badge:
`Often with: quartz, orthoclase, biotite` — hardcoded `PARAGENESIS_HINT` lookup (20 key minerals).

---

### v0.7d — Ceramics bridge

**Why**: Ryan's domain. No other mineral reference app ties directly to glaze chemistry.
Unique differentiator — connects AtomicLithosphere to Ground= and throws a line across
the entire ceramics stack.

**Glaze role annotations** (hardcoded `const GLAZE_ROLE` — geology-backed rationale):
```js
const GLAZE_ROLE = {
  'MIN-QUARTZ':        {role:'glass-former', chip:'glass',       note:'Primary SiO₂; raises MP, increases hardness'},
  'MIN-FELDSPAR-ORTH': {role:'flux+glass',   chip:'flux/glass',  note:'K₂O flux + SiO₂/Al₂O₃; backbone of most cone 6–10 glazes'},
  'MIN-FELDSPAR-PLAG': {role:'flux+glass',   chip:'flux/glass',  note:'Na₂O+CaO flux blend; lower MP than potash feldspar'},
  'MIN-CALCITE':       {role:'flux',         chip:'flux',        note:'CaO source; glossy surfaces, promotes crystal growth'},
  'MIN-DOLOMITE':      {role:'flux',         chip:'flux',        note:'CaO+MgO balanced flux; matte textures at cone 6–10'},
  'MIN-TALC':          {role:'flux',         chip:'flux',        note:'MgO source; matte, thermal shock resistance in low-fire'},
  'MIN-KAOLINITE':     {role:'refractory',   chip:'refractory',  note:'Al₂O₃+SiO₂; suspension agent, surface texture, opacity'},
  'MIN-WOLLASTONITE':  {role:'flux+glass',   chip:'flux/glass',  note:'CaSiO₃; low shrinkage, promotes bright whites'},
  'MIN-RUTILE':        {role:'colorant',     chip:'colorant',    note:'TiO₂; opacity, texture, blue-tan effects in reduction'},
  'MIN-CORUNDUM':      {role:'refractory',   chip:'refractory',  note:'Pure Al₂O₃; raises alumina without adding silica'},
  'MIN-GYPSUM':        {role:'flux',         chip:'flux',        note:'CaSO₄; rarely used due to sulfur off-gassing'},
  'MIN-MAGNETITE':     {role:'colorant',     chip:'colorant',    note:'Fe₃O₄; black, speckle and carbon trap in reduction'},
  'MIN-HEMATITE':      {role:'colorant',     chip:'colorant',    note:'Fe₂O₃; red/brown oxidation, green/tan in reduction'},
  'MIN-FLUORITE':      {role:'flux',         chip:'flux',        note:'CaF₂; powerful flux but toxic F₂ gas — use with care'},
  'MIN-APATITE':       {role:'flux',         chip:'flux',        note:'CaO+P₂O₅; opalescent effects, bone ash substitute'},
};
```

**UI on mineral card** — when mineral has a glaze role:
- Colored chip below formula: `flux` amber, `glass` blue, `refractory` gray, `colorant` red, `flux/glass` split
- Tooltip on hover: `note` text
- `[Open in Ground=]` button (only for minerals with oxide data):
  ```
  https://groundequals.com/?oxides=SiO2:46.5,Al2O3:39.5,K2O:11.8,...
  ```
  Build from `comp.wt_pct_oxide` — encode as URL query params, percent-encode.

**Filter**: Add `[🔥 Glaze materials]` button to filter bar — shows only minerals in `GLAZE_ROLE`.

---

## v0.8 — Chemistry Lab Expansion

### v0.8a — UMF calculator

**Why**: Unity Molecular Formula is how ceramic chemists compare glazes across recipes.
Turns raw oxide wt% into a normalized molar formula directly comparable regardless of
batch size.

**Algorithm** (add as `calcUMF(oxides)` function):
```
1. Input: { SiO2: 65.2, Al2O3: 17.1, K2O: 12.3, CaO: 5.4 } (wt%)
2. Molar equivalents: each / molecular_weight
   e.g. SiO2: 65.2/60.09 = 1.085, K2O: 12.3/94.2 = 0.131 ...
3. Sum flux oxides (RO + R₂O):
   RO  = MgO+CaO+BaO+SrO+ZnO+FeO+MnO+PbO
   R₂O = Na₂O+K₂O+Li₂O
   sum_flux = Σ(RO_mol) + Σ(R₂O_mol)
4. Divide all molar equivalents by sum_flux → UMF
5. Output: { K2O:0.62, CaO:0.38 | Al2O3:0.48 | SiO2:3.24 }
```

**Molecular weights** needed (extend `ATOMIC_MASS` to `OXIDE_MW` lookup):
```js
const OXIDE_MW = {
  SiO2:60.09, Al2O3:101.96, TiO2:79.87, Fe2O3:159.69, FeO:71.85,
  MgO:40.30,  CaO:56.08,   BaO:153.33, SrO:103.62,   ZnO:81.38,
  Na2O:61.98, K2O:94.20,   Li2O:29.88, MnO:70.94,    P2O5:141.94,
  B2O3:69.62, ZrO2:123.22, NiO:74.69,  CuO:79.55,    CoO:74.93,
};
```

**UI**: Second panel in Chemistry Lab (tab-within-tab: `[Parse Formula]` `[UMF]`):
- Input: oxide wt% table (auto-populated from formula parse, OR manual entry)
- Output: three-column UMF display (classic ceramic chemistry format):
  ```
  R₂O / RO        R₂O₃          RO₂
  K₂O   0.62      Al₂O₃  0.48   SiO₂  3.24
  CaO   0.38
  ──────────      ──────         ──────
  Σ = 1.00        0.48           3.24
  ```
- Mini Stull chart (180×180 canvas): dot placed at (SiO₂=3.24, Al₂O₃=0.48).
  Matte zone labeled (high Al₂O₃), glossy zone (high SiO₂). Understated grid.
- Buttons: `[View on Stull Atlas ↗]` → `https://stullatlas.app/?si=3.24&al=0.48`
           `[Open in Ground= ↗]` → `https://groundequals.com/?umf=K2O:0.62,...`

---

### v0.8b — Mineral mixer

**Why**: Model what happens when you combine raw minerals in a glaze batch. Essential
for ceramics — nobody uses pure oxides, they use minerals.

**UI**:
```
Mix:  [ Quartz ▾ ]  +  [ Orthoclase ▾ ]
Ratio: Quartz ━━━━●━━━━ Orthoclase   60 : 40
```
Drag slider → output re-calculates in real time (no debounce needed, < 1ms).

**Algorithm**:
```
blend[ox] = (ratioA/100 × mineralA.comp.wt_pct_oxide[ox] || 0)
           + (ratioB/100 × mineralB.comp.wt_pct_oxide[ox] || 0)
```
Renormalize to 100% (accounts for H₂O/volatile loss from some minerals).

**Output**: Blended oxide wt% table + element wt% + buttons:
`[→ UMF tab]` (pre-fills UMF input with blend),  `[Open in Ground= ↗]`

**Extend to 3-way**: `[+ Add third mineral]` link. When active: triangle slider
(canvas-based: `pointerdown` on triangle → barycentric coordinates → 3-way ratio).
3 mineral rows in table, each with its contribution columns.

---

### v0.8c — Reverse chemistry identification

**Why**: You have an XRF printout and want to know what mineral it came from.
Or you want to find the raw mineral that best matches a target oxide composition.

**Algorithm** (cosine similarity with log-transform):
```
1. Normalize query oxide vector to unit vector (after log(x+1) transform —
   handles orders of magnitude difference: SiO₂ 65% vs ZrO₂ 0.1%)
2. Same normalization for each mineral in MINERALS
3. cosine_sim(A, B) = dot(A, B) / (|A| × |B|)
4. Rank minerals descending by similarity
5. Show top 5 with percentage match bar
```

**UI**: Third tab in Chemistry Lab: `[Identify by Composition]`
```
Enter oxide analysis (wt%):
SiO₂ [65.2]  Al₂O₃ [17.1]  K₂O [12.3]  CaO [5.4]  MgO [   ]
[+ Add oxide]                                         [Identify ▶]

Results:
1. Orthoclase      91%  ████████████░░  KAlSi₃O₈
2. Muscovite       74%  █████████░░░░░  KAl₂(AlSi₃O₁₀)(OH)₂
3. Biotite         61%  ███████░░░░░░░  K(Mg,Fe)₃(AlSi₃O₁₀)(OH)₂
```
Click result → scroll to mineral card (or open modal).

---

### v0.8d — Ionic character bars

**Why**: Explains bonding behavior. Si-O is ~51% ionic but still forms a covalent network
→ hard and insoluble. Na-Cl is ~73% ionic → cleaves and dissolves. Pauling's formula is
dead simple and the visualization is striking.

**Algorithm** (Pauling 1932):
```
% ionic = (1 - exp(-0.25 × ΔEN²)) × 100
ΔEN = |EN_A - EN_B|
```

**Bond extraction**: Parse formula → assign bonds based on oxidation state pairing
(O bonds to everything that isn't O; Cl bonds to metal; etc.). Use `ATOM_DATA.en` for EN values.

**Output** (add as new section in Chemistry Lab results):
```
Bond ionicity:
Si–O  ████████░░░░░░░░  51% ionic
Ca–O  ████████████░░░░  79% ionic
Na–Cl ████████████████  73% ionic
C–O   ████████░░░░░░░░  22% ionic (mostly covalent)
```
Color gradient: covalent (teal `#4ecdc4`) ← → ionic (amber `#f5a623`).

---

## v0.9 — New Tabs

### v0.9a — P-T Stability Diagram

**Why**: The fundamental map of metamorphic petrology. Unique — no other mineral app
renders this interactively. Clicking a P-T point and seeing which minerals are stable
is genuinely useful for students and researchers.

**Canvas**: 580×440px. x = temperature 0–900°C, y = pressure 0–2.5 GPa.
Grid lines every 100°C / 0.25 GPa. Labels on axes.

**Metamorphic facies polygons** (P-T boundaries from Spear 1993 / Winter 2001):
```js
const PT_FACIES = [
  { name:'Zeolite',           color:'#d4edda', poly:[[0,0],[260,0],[260,0.28],[0,0.28]] },
  { name:'Sub-greenschist',   color:'#b8ddc8', poly:[[200,0.25],[380,0.25],[380,0.55],[200,0.55]] },
  { name:'Greenschist',       color:'#85c98a', poly:[[320,0.20],[530,0.20],[530,0.95],[350,1.05],[320,0.8]] },
  { name:'Amphibolite',       color:'#5aab60', poly:[[450,0.35],[720,0.35],[750,1.5],[500,1.5],[460,1.0]] },
  { name:'Granulite',         color:'#f4c56c', poly:[[660,0.30],[900,0.30],[900,1.2],[750,1.45],[660,1.0]] },
  { name:'Blueschist',        color:'#90caf9', poly:[[200,0.6],[460,0.6],[480,2.0],[200,2.0]] },
  { name:'Eclogite',          color:'#ce93d8', poly:[[560,1.5],[900,1.5],[900,3.0],[560,3.0]] },
  { name:'Contact (hornfels)',color:'#ffe0b2', poly:[[400,0],[700,0],[700,0.2],[400,0.2]] },
];
```

**Al₂SiO₅ triple point**: at (500°C, 0.38 GPa). Three labeled wedge sectors:
- Kyanite: high P (left of kyanite-sillimanite boundary)
- Sillimanite: high T (right of kyanite-sillimanite, above andalusite-sillimanite)
- Andalusite: low P (below ~0.4 GPa, 300–600°C)

**Geothermal gradient lines** from origin (0,0):
- Continental normal: 25°C/km → slope ≈ 925 °C/GPa (1km ≈ 0.027 GPa lithostatic)
- Oceanic: 30°C/km → slope ≈ 1110 °C/GPa
- Subduction cold: 10°C/km → slope ≈ 370 °C/GPa

**Mineral stability overlays** (click-toggleable dots/fields for 12 key minerals):
Kyanite field, Andalusite field, Sillimanite field, Staurolite (430–670°C, 0.4–1.1 GPa),
Chlorite (stable to ~600°C), Garnet nucleation (~500°C, 0.5 GPa+), Talc (subduction path).

**Interaction**:
- `mousemove` → compute T,P from canvas coords → tooltip: `"~470°C · ~0.8 GPa — Amphibolite facies"`
  + list minerals stable at that point
- Click → pin marker, persistent tooltip
- Click mineral name in overlay legend → highlight its field, dim others

---

### v0.9b — Paragenesis & Mineral Associations

**Why**: Field identification depends on context. Finding a green mineral? If it's with
tourmaline and beryl you're in a pegmatite (probably epidote or chlorite). The association
graph encodes that knowledge.

**Graph data** (~85 co-occurrence pairs, hardcoded from standard paragenetic tables):
```js
const PARAGENESIS_EDGES = [
  // Igneous associations
  {a:'MIN-QUARTZ',       b:'MIN-FELDSPAR-ORTH', w:5, env:'igneous'},
  {a:'MIN-FELDSPAR-ORTH',b:'MIN-BIOTITE',       w:4, env:'igneous'},
  {a:'MIN-OLIVINE',      b:'MIN-PYROXENE-AUG',  w:5, env:'igneous'},
  {a:'MIN-PYROXENE-AUG', b:'MIN-FELDSPAR-PLAG', w:5, env:'igneous'},
  {a:'MIN-MAGNETITE',    b:'MIN-PYROXENE-AUG',  w:3, env:'igneous'},
  {a:'MIN-APATITE',      b:'MIN-FELDSPAR-ORTH', w:3, env:'igneous'},
  // Metamorphic
  {a:'MIN-GARNET-ALM',   b:'MIN-MUSCOVITE',     w:4, env:'metamorphic'},
  {a:'MIN-GARNET-ALM',   b:'MIN-STAUROLITE',    w:5, env:'metamorphic'},
  {a:'MIN-STAUROLITE',   b:'MIN-KAOLINITE',     w:3, env:'metamorphic'},
  {a:'MIN-HORNBLENDE',   b:'MIN-FELDSPAR-PLAG', w:4, env:'metamorphic'},
  {a:'MIN-CHLORITE',     b:'MIN-MUSCOVITE',     w:4, env:'metamorphic'},
  {a:'MIN-EPIDOTE',      b:'MIN-CHLORITE',      w:4, env:'metamorphic'},
  {a:'MIN-CORUNDUM',     b:'MIN-GARNET-ALM',    w:3, env:'metamorphic'},
  // Sedimentary / diagenetic
  {a:'MIN-CALCITE',      b:'MIN-DOLOMITE',      w:4, env:'sedimentary'},
  {a:'MIN-QUARTZ',       b:'MIN-KAOLINITE',     w:4, env:'sedimentary'},
  {a:'MIN-GYPSUM',       b:'MIN-ANHYDRITE',     w:5, env:'sedimentary'},
  {a:'MIN-HALITE',       b:'MIN-GYPSUM',        w:3, env:'sedimentary'},
  // Hydrothermal
  {a:'MIN-PYRITE',       b:'MIN-FLUORITE',      w:4, env:'hydrothermal'},
  {a:'MIN-PYRITE',       b:'MIN-QUARTZ',        w:5, env:'hydrothermal'},
  {a:'MIN-FLUORITE',     b:'MIN-CALCITE',       w:4, env:'hydrothermal'},
  {a:'MIN-HEMATITE',     b:'MIN-QUARTZ',        w:3, env:'hydrothermal'},
  // Pegmatite
  {a:'MIN-TOURMALINE',   b:'MIN-BERYL',         w:3, env:'pegmatite'},
  {a:'MIN-TOURMALINE',   b:'MIN-MUSCOVITE',     w:4, env:'pegmatite'},
  {a:'MIN-BERYL',        b:'MIN-FELDSPAR-ORTH', w:4, env:'pegmatite'},
  {a:'MIN-APATITE',      b:'MIN-TOURMALINE',    w:3, env:'pegmatite'},
  {a:'MIN-TOPAZ',        b:'MIN-FLUORITE',      w:3, env:'pegmatite'},
  {a:'MIN-ZIRCON',       b:'MIN-FELDSPAR-ORTH', w:3, env:'pegmatite'},
  // ... ~60 more from DHZ and Dana's
];
```

**Force-directed layout** (pure Canvas, no D3 dependency — ~120 lines):
```
attractive force: F_attr = k_a × (d - L₀)  where L₀ = 80px rest length
repulsive force:  F_rep  = k_r / d²
velocity damping: v *= 0.85 per tick
```
60fps `requestAnimationFrame`, settles in ~4 seconds. After settle, reduce damping to 0.98
so it stays "live" with slight drift.

Node rendering:
- Radius: `8 + degree × 2` (more connected = bigger)
- Color: by `mineral_group` (silicate=green, oxide=orange, carbonate=yellow, sulfide=gray, halide=blue, sulfate=teal, phosphate=purple)
- Label: mineral name in IBM Plex Mono 10px, white, below node

Edge rendering:
- Width: `weight × 0.8`px
- Color: env palette (igneous=`#e88c4a`, metamorphic=`#7ac97a`, sedimentary=`#e8d46a`, hydrothermal=`#6ab4e8`, pegmatite=`#c06ae8`)

**Filter row**: env buttons above graph. Click = toggle that env's edges. Multiple active.
**Click node**: open mineral detail modal (same as clicking mineral card in Minerals tab).
**Hover node**: highlight all direct neighbors, dim everything else.

---

## v1.0 — Deploy + Core Infrastructure

### v1.0a — Deploy to atomiclithosphere.com

**Pattern**: Identical to `ground-equals-engine` which runs live on Fly.io.

**New files to create**:
```
Dockerfile:
  FROM python:3.12-slim
  WORKDIR /app
  COPY requirements.txt .
  RUN pip install -r requirements.txt --no-cache-dir
  COPY . .
  EXPOSE 8080
  CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8080"]

requirements.txt:
  fastapi==0.115.6
  uvicorn[standard]==0.30.6
  aiosqlite==0.20.0

fly.toml:
  app = "atomiclithosphere"
  primary_region = "ord"
  [http_service]
    internal_port = 8080
    force_https = true
    auto_stop_machines = true
    auto_start_machines = true
```

**Deploy command** (same pattern as groundequals.com):
```
cmd /c "cd /d C:\rje\dev\atomiclithosphere && C:\Users\PC\.fly\bin\flyctl.exe deploy --ha=false"
```

**DNS**: Porkbun A record for `atomiclithosphere.com` → Fly.io assigned IP.
Check IP: `flyctl ips list -a atomiclithosphere`.

**New endpoint**: `GET /api/minerals/random` → random mineral dict.
Used by landing page for "Mineral of the Day" widget (name, formula, crystal system, one color).

---

### v1.0b — Specimen image upload

**Backend changes to `server.py`**:
- `POST /api/specimens/{id}/image` — `UploadFile`, save to `data/images/{id}.jpg`,
  generate 200×200 thumb at `data/images/{id}_thumb.jpg` using Pillow
- `GET /api/specimens/{id}/image` — `FileResponse` from `data/images/{id}.jpg`
- `GET /api/specimens/{id}/thumb` — `FileResponse` from `data/images/{id}_thumb.jpg`
- Schema migration: `ALTER TABLE specimens ADD COLUMN image_path TEXT` (run once, idempotent)

**Frontend in `explore.html`**:
- Drag-drop zone at top of specimen modal: dashed border, `dragover`/`drop` events
- `FileReader` → preview `<img>` in modal (client-side preview before upload)
- On form submit: first POST specimen data → get id → then POST image if present
- Specimen cards: show `<img>` thumbnail if `image_path` exists (loaded from `/thumb` endpoint)

**Pillow requirement**: add `Pillow==10.3.0` to `requirements.txt`. Already available in Python 3.12 pip.

---

### v1.0c — FTS5 global search

**Backend — DB migration** (run once in `init_db.py` or separate `_migrate_fts.py`):
```sql
CREATE VIRTUAL TABLE IF NOT EXISTS search_fts USING fts5(
  entity_type UNINDEXED,
  entity_id   UNINDEXED,
  name,
  content,
  tokenize = "unicode61 remove_diacritics 1"
);
-- Populate:
INSERT INTO search_fts
  SELECT 'mineral', mineral_id, name,
    ideal_formula || ' ' || mineral_group || ' ' || crystal_system || ' '
    || streak || ' ' || luster || ' ' || environment
  FROM minerals;
INSERT INTO search_fts
  SELECT 'rock', rock_id, name,
    category || ' ' || subcategory || ' ' || texture || ' ' || formation_process
  FROM rocks;
INSERT INTO search_fts
  SELECT 'specimen', specimen_id, label_name,
    COALESCE(notes,'') || ' ' || COALESCE(locality,'') || ' ' || COALESCE(color,'')
  FROM specimens;
```

**New API endpoint**: `GET /api/search?q=garnet&limit=20`
```python
rows = db.execute(
    "SELECT entity_type, entity_id, name, snippet(search_fts,3,'<b>','</b>','…',10) as snippet
     FROM search_fts WHERE search_fts MATCH ? ORDER BY rank LIMIT ?",
    [query, limit]
)
return {"results": rows}
```

**Frontend**:
- Global search bar in header (always visible, `position: sticky`)
- `Cmd/Ctrl + K` → focus search input, `Esc` → blur + clear
- `input` event → debounce 250ms → fetch `/api/search?q=...` → show dropdown
- Results grouped by type: **Minerals (3)** / **Rocks (1)** / **Specimens (2)**
- Click result → navigate to entity (switch tab + scroll to card or open modal)
- Hit Enter → go to first result

---

### v1.0d — Specimen QR labels

**Why**: Physical cabinet specimens need labels. Printable QR codes + formatted labels
at 300dpi are a real-world workflow need.

**Libraries** (CDN, lazy-loaded when "Print Label" clicked for first time):
- `qrcode.js` (15KB) — `QRCode` class, generates to canvas
- Canvas API only for layout — no jsPDF needed

**Label canvas** (900×600px = 3×2 inches at 300dpi):
```
┌──────────────────────────────────────────────┐
│ [QR 200×200] │  Almandine Garnet              │
│              │  Fe₃Al₂(SiO₄)₃                 │
│              │  ──────────────────────────     │
│              │  Mohs: 7–7.5  ·  Den: 4.1      │
│              │  Crystal: Cubic                 │
│              │  Locality: Wrangell, AK         │
│              │  Collected: 2023-08             │
│              │  ──────────────────────────     │
│              │  atomiclithosphere.com          │
└──────────────────────────────────────────────┘
```
QR encodes: `https://atomiclithosphere.com/specimens/{id}` (future public URL).

**Button**: `🖨 Print Label` on each specimen card. Opens `window.open` with `<img>` of canvas PNG → `window.print()`. Print CSS: `@media print { body { margin: 0 } }`.

---

## v1.1 — Optical Properties + Localities Map

### v1.1a — Optical properties data

**Data added to MINERALS array** (new `optical` key — 28 of 35 minerals have meaningful optical data):
```js
// Example entries:
{ mineral_id:'MIN-QUARTZ', ...,
  optical:{ type:'uniaxial+', n_o:1.544, n_e:1.553, biref:0.009,
            2V:null, dispersion:'none', pleoch:'none',
            extinction:'parallel', elong:'+' }
},
{ mineral_id:'MIN-CALCITE', ...,
  optical:{ type:'uniaxial-', n_o:1.658, n_e:1.486, biref:0.172,
            2V:null, dispersion:'none', pleoch:'none',
            extinction:'parallel', elong:'-' }
},
{ mineral_id:'MIN-HORNBLENDE', ...,
  optical:{ type:'biaxial-', n_alpha:1.615, n_beta:1.643, n_gamma:1.655,
            biref:0.040, 2V:65, dispersion:'r>v', pleoch:'green to brown',
            extinction:'inclined 15°', elong:'+' }
},
```
Isotropic minerals (halite, fluorite, garnet, spinel, magnetite): `{ type:'isotropic', n:1.434 }`
Opaque minerals (pyrite, hematite, magnetite): `{ type:'opaque' }`

**UI on mineral card**: Collapsible "Optical" section (expand chevron):
```
Type: Uniaxial (+)     RI: nω = 1.544, nε = 1.553
Birefringence: δ = 0.009  (1st-order white)   2V: —
Pleochroism: none     Extinction: parallel
Elongation: (+)
```
PPL/XPL toggle — changes which properties are emphasized (XPL highlights birefringence + extinction angle).

**Michel-Lévy color reference**: Canvas-drawn stripe chart (~300×60px) showing interference
colors from 0 to 1800nm (retardation). Dot placed at `Δ = thickness × δ = 0.03mm × δ`.
Classical reference: 0–550nm = grays, 550–1100nm = 1st order colors, etc.

**"Identify by optics" filter** (add as 4th Chemistry Lab sub-tab, or separate Minerals tab filter):
```
Birefringence δ: [ 0.000 ] – [ 0.020 ]
Crystal system:  [ any ▾ ]
Optic sign:      [ any ▾ ]
                 [ Search ]
```
Filters MINERALS where `optical.biref` in range + system/sign match.

---

### v1.1b — Localities map

**Library**: Leaflet.js 1.9.4 (CDN, 42KB CSS + 139KB JS). OpenStreetMap tiles.
Lazy-load on tab activation (identical pattern to Three.js in gallery tab).

**Tab**: Add 6th tab `[🗺 Localities]` to explore.html nav. Tab `data-tab="map"`.

**Type locality data** (hardcoded `const TYPE_LOCALITY` — 30 entries):
```js
const TYPE_LOCALITY = {
  'MIN-FLUORITE':      {lat:53.33, lng:-1.80, label:'Blue John Cavern, Derbyshire, UK'},
  'MIN-TOURMALINE':    {lat:-19.5, lng:-44.0, label:'Minas Gerais, Brazil'},
  'MIN-ZIRCON':        {lat:7.0,   lng:80.0,  label:'Ratnapura, Sri Lanka (historical)'},
  'MIN-BERYL':         {lat:-19.5, lng:-44.0, label:'Minas Gerais, Brazil (Emerald)'},
  'MIN-CORUNDUM':      {lat:25.0,  lng:97.0,  label:'Mogok, Myanmar (Ruby/Sapphire)'},
  'MIN-GARNET-ALM':    {lat:61.4,  lng:-141.7,label:'Wrangell, AK, USA'},
  'MIN-TOPAZ':         {lat:51.5,  lng:12.7,  label:'Schneckenstein, Saxony (type locality)'},
  'MIN-HALITE':        {lat:49.9,  lng:18.9,  label:'Wieliczka Salt Mine, Poland'},
  'MIN-GYPSUM':        {lat:48.7,  lng:8.7,   label:'Montmartre, Paris (historical plaster)'},
  'MIN-PYRITE':        {lat:37.5,  lng:-5.8,  label:'Río Tinto, Spain'},
  // ...
};
```

**Specimen geocoding**: On `POST /api/specimens` — if `locality` text is provided,
attempt reverse geocode via Nominatim: `https://nominatim.openstreetmap.org/search?q={locality}&format=json&limit=1`.
Rate limit: 1 req/s (add 1s delay in server). Cache: store `locality_lat`, `locality_lng` in specimens table.
Schema migration: `ALTER TABLE specimens ADD COLUMN locality_lat REAL; ALTER TABLE specimens ADD COLUMN locality_lng REAL;`

**Map layers** (Leaflet layer groups, toggle buttons above map):
- `[● Type localities]` — one marker per mineral in TYPE_LOCALITY
- `[● My specimens]`  — markers for specimens with geocoded locality
- `[● Both]` — default

**Marker popup**: Name, formula badge, thumbnail (if any), "→ mineral card" link.
Type locality markers use mineral CPK color as marker color (custom Leaflet DivIcon).

---

## v1.2 — Crystal Animations + Planetary

### v1.2a — Crystal structure animations

**Temperature slider** (add below 3D Gallery controls, 0–1400°C):
```
25°C ━━━━━●━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 1400°C
     [▶ Animate]
```

**Thermal vibration**:
Each atom gets `userData.phase = Math.random() * 2 * Math.PI` and
`userData.basePos = original_position` at scene creation.
Per-frame update:
```js
const amplitude = 0.015 + 0.0012 * (T - 25) / 100;
atoms.forEach(mesh => {
  const t = clock.getElapsedTime();
  mesh.position.x = mesh.userData.basePos.x + amplitude * Math.sin(t * 12 + mesh.userData.phase);
  mesh.position.y = mesh.userData.basePos.y + amplitude * Math.sin(t * 11 + mesh.userData.phase * 1.3);
  mesh.position.z = mesh.userData.basePos.z + amplitude * Math.sin(t * 10 + mesh.userData.phase * 0.7);
});
```
Anisotropic jitter (different frequencies on x/y/z) looks more physically correct than
isotropic noise.

**Phase transition events** (hardcoded `const PHASE_EVENTS`):
```js
const PHASE_EVENTS = {
  'MIN-QUARTZ':   [{T:573,  label:'α→β inversion', desc:'Si-O-Si angles straighten. Rapid 0.45% volume change. Cracking risk on cooling.'}],
  'MIN-CALCITE':  [{T:900,  label:'Decarbonation',  desc:'CaCO₃ → CaO + CO₂↑. Structure collapses.'}],
  'MIN-KAOLINITE':[{T:550,  label:'→ Metakaolin',   desc:'OH groups expelled. Amorphous layer structure.'},
                   {T:1050, label:'→ Mullite',       desc:'Acicular mullite needles nucleate. Vitrification begins.'}],
  'MIN-GYPSUM':   [{T:120,  label:'→ Bassanite',    desc:'Partial dehydration: CaSO₄·½H₂O (plaster of Paris)'},
                   {T:200,  label:'→ Anhydrite',     desc:'Complete dehydration: CaSO₄'}],
  'MIN-FLUORITE': [{T:1418, label:'Melting',         desc:'mp 1418°C. Becomes CaF₂ melt.'}],
  'MIN-HALITE':   [{T:801,  label:'Melting',         desc:'mp 801°C. NaCl ionic liquid.'}],
};
```
At transition T: brief emissive flash (white glow), atoms jitter outward 0.5× then re-settle,
event label banner appears for 3 seconds.

**Crystal growth mode**: Button `[▶ Grow crystal]`. Hides all atoms, then reveals them
one-by-one in crystallization order (anion framework first, then cation sites):
- Each atom fades in: `opacity 0 → 1` over 200ms + small radial burst
- Speed: one atom per `800ms / total_atoms * 20` (adjust for dramatic timing)
- Ordering: O atoms first, then by decreasing electronegativity of cation

---

### v1.2b — Planetary cross-section

**Canvas**: 520×520px. Concentric circle cross-section. Click zones to explore.

**Zones** (radii in km → map to canvas pixels, outer radius = 250px):
```js
const EARTH_ZONES = [
  {name:'Inner core',   r0:0,    r1:1220, color:'#e85c20',
   T:'5100–6000°C', P:'330–360 GPa', minerals:['ε-Fe (hcp iron)','Fe-Ni alloy (solid)']},
  {name:'Outer core',   r0:1220, r1:3480, color:'#e88c0e',
   T:'3700–5100°C', P:'136–330 GPa', minerals:['liquid Fe-Ni-S alloy','no crystalline minerals']},
  {name:'Lower mantle', r0:3480, r1:5700, color:'#8a6030',
   T:'2200–3700°C', P:'24–136 GPa',  minerals:['bridgmanite (MgSiO₃ perovskite)','ferropericlase','Ca-perovskite']},
  {name:'Transition zone',r0:5700,r1:6000,color:'#a07848',
   T:'1400–2200°C', P:'13–24 GPa',   minerals:['wadsleyite','ringwoodite (olivine polymorphs)','majorite garnet']},
  {name:'Upper mantle', r0:6000, r1:6271, color:'#7a9a60',
   T:'300–1400°C',  P:'0–13 GPa',    minerals:['olivine','orthopyroxene','clinopyroxene','garnet']},
  {name:'Oceanic crust',r0:6336, r1:6371, color:'#607090',
   T:'0–500°C',     P:'0–0.3 GPa',   minerals:['plagioclase (An₅₀₋₉₀)','augite','olivine','magnetite']},
  {name:'Continental crust',r0:6311,r1:6371,color:'#c09060',
   T:'0–600°C',     P:'0–0.8 GPa',   minerals:['quartz','orthoclase','plagioclase','biotite','hornblende']},
];
```

**Mineral links**: Where zone minerals match MINERALS array entries (olivine, orthoclase, etc.)
→ render as clickable links → navigate to Minerals tab + open card.

**Info panel** (right of canvas, 220px): When zone clicked:
```
Upper Mantle
━━━━━━━━━━━━━━━━━━━━
Depth:    30 – 410 km
Pressure: 0 – 13 GPa
Temp:     300 – 1400°C
Seismic:  Vp 7.9–8.7 km/s
          Vs 4.4–4.9 km/s
━━━━━━━━━━━━━━━━━━━━
Minerals:
→ Olivine (Fo90)
→ Enstatite
→ Diopside (Augite)
→ Pyrope Garnet
```
Mineral names are links. Depth scale on left of canvas (km + km depth labels).

---

## v1.3 — Ceramics Deep Integration

### v1.3a — Firing behavior timelines

**Why**: The bridge between geology and ceramics practice. The exact same minerals in
a glaze batch undergo the same phase transitions as minerals in a metamorphic rock —
just at 1000°C instead of 500°C and at 1 atm instead of 1 GPa.

**Data** (`const FIRING_DATA` — 15 ceramics-relevant minerals):
```js
const FIRING_DATA = {
  'MIN-KAOLINITE': [
    {T:25,   event:'Start',             desc:'Al₂Si₂O₅(OH)₄ — plastic clay. Layer structure intact.'},
    {T:100,  event:'Mechanical water',  desc:'Free pore water evaporates. ~1% shrinkage.'},
    {T:350,  event:'Organic burnout',   desc:'Organic matter oxidizes. CO₂ off-gassing through pores.'},
    {T:550,  event:'→ Metakaolin',      desc:'Structural OH expelled. Layer structure collapses to amorphous Al₂Si₂O₇. Major shrinkage ~5%.'},
    {T:900,  event:'→ Al-Si spinel',    desc:'Al-Si spinel phase nucleates from metakaolin. Transitional.'},
    {T:1050, event:'→ Mullite (1°)',    desc:'Acicular mullite (3Al₂O₃·2SiO₂) needles form. Amorphous SiO₂ matrix.'},
    {T:1200, event:'→ Mullite (2°)',    desc:'Continued mullite growth. Viscous glass flows between needles.'},
    {T:1300, event:'Stoneware body',    desc:'Dense vitrified body: mullite needles in glass matrix. <1% porosity.'},
  ],
  'MIN-QUARTZ': [
    {T:25,  event:'α-Quartz',          desc:'SiO₂ trigonal — stable low-temperature form.'},
    {T:573, event:'α→β inversion',     desc:'Displacive: Si-O-Si angle change. 0.45% vol expansion. Cracking risk on cooling.'},
    {T:870, event:'β→Tridymite',       desc:'Reconstructive (rare/kinetically hindered). Metastable.'},
    {T:1470,event:'→Cristobalite',     desc:'Another SiO₂ polymorph. Dangerous inversion at 220°C on cooling.'},
    {T:1713,event:'Melting',           desc:'SiO₂ glass. Viscosity extremely high (~10⁷ Pa·s at 1800°C).'},
  ],
  'MIN-CALCITE': [
    {T:25,  event:'CaCO₃',            desc:'Trigonal. Calcite — primary flux in cone 06–6 glazes.'},
    {T:600, event:'Early decomp.',    desc:'Begins releasing CO₂ slowly in glaze matrix above 600°C.'},
    {T:900, event:'→ CaO + CO₂',     desc:'Rapid decarbonation. Lime (CaO) formed — highly reactive. Bloating risk if too rapid.'},
    {T:1000,event:'CaO → glass',      desc:'CaO dissolves into silicate melt. Acts as powerful flux above 1100°C.'},
  ],
  'MIN-FELDSPAR-ORTH': [
    {T:25,  event:'Orthoclase',       desc:'KAlSi₃O₈ — backbone of most stoneware glazes.'},
    {T:600, event:'Premelting',       desc:'Minor softening at grain boundaries.'},
    {T:1150,event:'Eutectic melt',    desc:'K₂O-Al₂O₃-SiO₂ eutectic. Feldspar begins melting (~15% liquid).'},
    {T:1220,event:'Viscous melt',     desc:'50%+ liquid. Potassium glass. Flows and seals glaze surface.'},
  ],
  'MIN-TALC': [
    {T:25,  event:'Mg₃Si₄O₁₀(OH)₂',  desc:'Phyllosilicate — important MgO source for matte glazes.'},
    {T:800, event:'Dehydroxylation',   desc:'OH groups expelled. Forms enstatite (MgSiO₃) + amorphous SiO₂.'},
    {T:900, event:'→ Enstatite',       desc:'Crystalline MgSiO₃ forms. Can cause crawling if excessive.'},
    {T:1200,event:'→ Clinoenstatite',  desc:'Monoclinic polymorph. Glaze matting agent.'},
  ],
  // GYPSUM, ANHYDRITE, DOLOMITE, WOLLASTONITE, RUTILE, MAGNETITE, HEMATITE, FLUORITE, APATITE, CHLORITE
};
```

**UI**: When mineral has `FIRING_DATA[id]` entry:
- Add `[🔥 Firing]` tab to mineral detail modal
- Vertical timeline: temperature on y-axis (0 at top, max at bottom), event nodes with labels
- Current temperature dot: draggable → shows the event label for current T
- Ties to gallery temperature slider (v1.2a) — same `currentTemp` state variable

---

### v1.3b — Glaze batch calculator

**UI**: Full-panel tool (add as 5th Chemistry Lab sub-tab or new 7th explore.html tab):
```
Glaze Batch Calculator

Mineral              Weight(g)  SiO₂   Al₂O₃  K₂O   CaO   MgO   TiO₂
Potash Feldspar       [40.0]    26.4    7.4    6.7   —     —     —
Silica / Quartz       [25.0]    25.0    —      —     —     —     —
Whiting               [15.0]    —       —      —     8.4   —     —
Kaolin                [10.0]    4.7    3.9    —     —     —     —
Talc                  [10.0]    6.3    —      —     —     2.5   —
[+ Add mineral ▾]
─────────────────────────────────────────────────────────────────────
Total                 100.0     62.4   11.3   6.7   8.4   2.5   —

[ Calculate UMF ]  [ Open in Ground= ↗ ]  [ Open in Stull Atlas ↗ ]
```

**Available minerals**: only those in `GLAZE_ROLE` (14 minerals). Dropdown sorted by
ceramic usage frequency. Remove row via `✕` button.

**Auto-sum**: Updates as weights change (no submit button — real-time).
`input` event → recalculate column contributions → update totals row.

**Send to Ground=**: Encodes `wt_pct_oxide` totals as URL params — same as Ceramics Bridge button.

---

## v2.0 — ML Identification

### v2.0a — Photo identification

**Model**: MobileNetV3-Small fine-tuned on mineral photos (35 classes = 35 minerals).
**Training data**: Mindat.org image API (free, 5 req/s) — 100–200 photos per mineral.
**Fine-tuning**: TensorFlow Python, export to TensorFlow.js SavedModel format (~3MB).
**Runtime**: TensorFlow.js 4.x CDN, lazy-loaded. Runs in browser, ~150ms/inference on mid-range GPU.

**New tab**: `[📷 Identify]`

**UI**:
```
[ 📷 Take Photo ]  or  [ 📁 Upload Image ]

    [preview area — 300×300px, object-fit:cover]

[▶ Identify]

Results (suggestion only — lighting and habit vary):
  1. Quartz             87%  ████████████░
  2. Calcite             8%  ██░░░░░░░░░░░
  3. Feldspar            3%  █░░░░░░░░░░░░

⚠ Mineral photo ID is difficult. Treat as starting point, not diagnosis.
```

Camera access: `navigator.mediaDevices.getUserMedia({ video: true })` → `<video>` element →
`canvas.drawImage(video)` → tensor.

---

### v2.0b — Optical key (decision tree)

**Why**: A well-designed key is faster than a search. Diagnosis in ~5 questions.

**Property sequence** (ordered by most-diagnostic first):
1. **Luster**: metallic / adamantine / vitreous / resinous / pearly / silky / earthy
2. **Streak color** (if not metallic)
3. **Hardness bracket**: <2.5 / 2.5–3.5 / 3.5–5.5 / 5.5–6.5 / >6.5
4. **Cleavage**: none / 1-dir / 2-dir ~90° / 2-dir oblique / 3-dir cubic / 3-dir rhomb / 4-dir oct
5. **Crystal form**: massive / prismatic / platy / cubic / octahedral / rhombohedral / other

**Algorithm**: Start with all 35 minerals as candidates. Each answer applies a filter.
Show remaining count: `"35 → 12 → 4 → 2"`. Final candidates shown with
differentiating properties highlighted.

**UI**: Stepped card wizard. `[← Back]` at each step. "Skip" option for unknown properties.

---

### v2.0c — Raman spectrum matcher

**UI**: Paste peaks as comma-separated cm⁻¹ values: `465, 206, 356`

**Algorithm**:
```
For each mineral in RAMAN_PEAKS:
  score = 0
  for each reference_peak:
    min_dist = min(|reference_peak - query_peak| for query_peak in query)
    if min_dist <= 15:  // ±15 cm⁻¹ tolerance
      score += 1 / (1 + min_dist / 5)
  normalized_score = score / len(reference_peaks) × 100
```

**Reference peaks** (from RRUFF database — major modes only):
```js
const RAMAN_PEAKS = {
  'MIN-QUARTZ':    [465, 206, 356, 128, 263],    // 465 = Si-O-Si symmetric stretch
  'MIN-CALCITE':   [1086, 714, 283, 156, 1435],  // 1086 = CO₃ ν₁
  'MIN-DOLOMITE':  [1097, 723, 300, 176],
  'MIN-HEMATITE':  [225, 291, 409, 498, 612],
  'MIN-MAGNETITE': [665, 310, 193, 538],
  'MIN-GYPSUM':    [1008, 415, 493, 618, 1136],
  'MIN-FLUORITE':  [322],                         // single strong mode
  'MIN-APATITE':   [962, 431, 579, 1042, 1075],  // 962 = PO₄ ν₁
  'MIN-HALITE':    [0], // inactive (no Raman active mode — use absence as clue)
  'MIN-CORUNDUM':  [418, 378, 430, 451, 578, 645, 751],
  'MIN-RUTILE':    [447, 612, 143],               // 143 = Eg mode
  'MIN-ZIRCON':    [1008, 974, 438, 215],         // 1008 = νAs(SiO₄)
  // ... add remaining on access to RRUFF data
};
```

---

## Architecture (v1.0 target)

```
atomiclithosphere/
├── schema.sql                    # 28-table SQLite schema
├── init_db.py                    # DB init + seed (35 minerals, 12 rocks)
├── formula_engine.py             # Chemical formula parser
├── populate_compositions.py      # Formula → compositions table
├── server.py                     # FastAPI (port 8801 local / 8080 Fly.io)
├── index.html                    # Landing page
├── explore.html                  # Full SPA (5→7 tabs, data embedded)
├── _check.py                     # DB verification
├── _add_minerals.py              # Bulk insertion script (reference/archived)
├── Dockerfile                    # Fly.io deploy (v1.0)
├── fly.toml                      # Fly.io config (v1.0)
├── requirements.txt              # fastapi, uvicorn, aiosqlite, Pillow
├── data/
│   ├── atomiclithosphere.db      # SQLite WAL mode
│   └── images/                   # Specimen photos (v1.0)
└── atomiclithosphere_project_master.json
```

## API Endpoints (v1.0 target)

| Method | Path | Description |
|--------|------|-------------|
| GET | /api/status | Health + table counts |
| GET | /api/minerals | Search by name/group/system |
| GET | /api/minerals/{id} | Single mineral + composition |
| GET | /api/minerals/random | Random mineral (landing page widget) |
| GET | /api/rocks | Search by name/category |
| GET | /api/rocks/{id} | Single rock detail |
| GET | /api/specimens | Search with filters |
| GET | /api/specimens/{id} | Specimen + composition |
| POST | /api/specimens | Create specimen |
| PATCH | /api/specimens/{id} | Update specimen fields |
| DELETE | /api/specimens/{id} | Remove specimen |
| POST | /api/specimens/{id}/image | Upload specimen photo (v1.0) |
| GET | /api/specimens/{id}/image | Serve original photo (v1.0) |
| GET | /api/specimens/{id}/thumb | Serve thumbnail (v1.0) |
| POST | /api/chemistry/parse | Parse formula → elements/mass/wt% |
| GET | /api/search | FTS5 global search (v1.0) |
| GET | /api/vocabularies | All vocab sets with terms |
| GET | /api/compositions/{type}/{id} | Composition lookup |

## Stack

| Layer | Tech |
|-------|------|
| Backend | Python 3.12, FastAPI, uvicorn, aiosqlite |
| Database | SQLite WAL mode, FTS5 (v1.0) |
| 3D | Three.js r176 — CDN ES module, lazy-loaded on gallery tab |
| Map | Leaflet.js 1.9 — CDN, lazy-loaded on localities tab (v1.1) |
| ML | TensorFlow.js 4.x — CDN, lazy-loaded on identify tab (v2.0) |
| Fonts | IBM Plex Sans + IBM Plex Mono (Google Fonts) |
| Palette | basalt `#0c0c0e` · feldspar `#f0ebe3` · iron oxide `#c05a35` · olivine `#6b9b5e` |
| Deploy | Fly.io — Dockerfile + fly.toml (v1.0) |
| Hosting | No bundler — single-file HTML, all JS/data inline |

## Cross-project integrations

| Project | Integration |
|---------|-------------|
| groundequals.com | UMF deeplink from Chemistry Lab; `[Open in Ground=]` on mineral glaze-role cards; glaze batch calc export |
| stullatlas.app | Stull chart position deeplink: `?si=X.XX&al=X.XX` from UMF output |
| ceramictransitions.com | Temperature slider → `[View crystal structure animation ↗]` link to WebXR firing journey |
| atomus.space | `[Atomic scale ↗]` link from mineral card → matching nanoparticle/glass simulation |

## Opus 4.8 Expansion (2026-06-01)

_Auto-appended by DEV_SWEEP_2026-06 ENVISION phase. Additive._

**Audit snapshot:** 2 P0 (FTP password in `_deploy.ps1:6`; full-control Porkbun DNS API key+secret in `_dns_fly.py:2-3` — both in tracked source). Otherwise a solid FastAPI core with accurate plan alignment (v0.5).

### Near-term (audit remediation)

- Revoke + rotate ALL THREE credentials (FTP password, Porkbun API key, secret); scrub git history; delete/env-source the one-time `_dns_fly.py`.
- Port `_add_minerals.py:3` off `C:\rje\...` to `Path(__file__).parent`; restrict wildcard CORS to the production domain.

### Mid-term (capability)

- Narrow the bare `except Exception` in `populate_compositions.py`; reconcile the explore.html v0.9 vs plan v0.5 version label.
- Add a deploy smoke test hitting the 14 endpoints post-Fly-deploy.

### Long-term (vision)

- Expand the mineral/rock corpus and composition pipeline; consider sharing the chemistry/composition model with the atlas/ceramic-engine fleet rather than maintaining a parallel one.

### Next 3 concrete actions

1. Revoke/rotate the FTP + Porkbun DNS credentials (highest fleet risk).
2. Scrub the secrets from git history.
3. De-Windows `_add_minerals.py` + lock CORS.
