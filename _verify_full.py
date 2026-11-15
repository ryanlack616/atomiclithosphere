"""Quick verification of all populated tables."""
import sqlite3

DB = "data/atomiclithosphere.db"
conn = sqlite3.connect(DB)
c = conn.cursor()

print("=== crystal_structures (all mineral_ids) ===")
rows = c.execute("SELECT mineral_id FROM crystal_structures ORDER BY mineral_id").fetchall()
for r in rows:
    print(f"  {r[0]}")
print(f"  COUNT: {len(rows)}")

print("\n=== mineral_associations (first 15) ===")
rows = c.execute("SELECT mineral_a, mineral_b, context FROM mineral_associations ORDER BY mineral_a, mineral_b LIMIT 15").fetchall()
for r in rows:
    print(f"  {r[0]:30s} ↔ {r[1]:30s}  [{r[2]}]")
total = c.execute("SELECT COUNT(*) FROM mineral_associations").fetchone()[0]
print(f"  TOTAL: {total}")

# Check for any FK violations
print("\n=== FK checks ===")
bad_a = c.execute("SELECT mineral_a FROM mineral_associations WHERE mineral_a NOT IN (SELECT mineral_id FROM minerals)").fetchall()
bad_b = c.execute("SELECT mineral_b FROM mineral_associations WHERE mineral_b NOT IN (SELECT mineral_id FROM minerals)").fetchall()
print(f"  mineral_associations bad mineral_a: {len(bad_a)}  {[r[0] for r in bad_a]}")
print(f"  mineral_associations bad mineral_b: {len(bad_b)}  {[r[0] for r in bad_b]}")

bad_rm = c.execute("SELECT mineral_id FROM rock_minerals WHERE mineral_id NOT IN (SELECT mineral_id FROM minerals)").fetchall()
bad_rr = c.execute("SELECT rock_id FROM rock_minerals WHERE rock_id NOT IN (SELECT rock_id FROM rocks)").fetchall()
print(f"  rock_minerals bad mineral_id: {len(bad_rm)}  {[r[0] for r in bad_rm]}")
print(f"  rock_minerals bad rock_id: {len(bad_rr)}  {[r[0] for r in bad_rr]}")

bad_cs = c.execute("SELECT mineral_id FROM crystal_structures WHERE mineral_id NOT IN (SELECT mineral_id FROM minerals)").fetchall()
print(f"  crystal_structures bad mineral_id: {len(bad_cs)}  {[r[0] for r in bad_cs]}")

bad_ei = c.execute("SELECT subject_id FROM external_identifiers WHERE subject_type='mineral' AND subject_id NOT IN (SELECT mineral_id FROM minerals)").fetchall()
print(f"  external_identifiers bad subject_id: {len(bad_ei)}  {[r[0] for r in bad_ei]}")

print("\n=== rock_minerals (all) ===")
rows = c.execute("SELECT r.name, rm.mineral_id, rm.role FROM rock_minerals rm JOIN rocks r ON rm.rock_id = r.rock_id ORDER BY r.name, rm.mineral_id").fetchall()
for r in rows:
    print(f"  {r[0]:20s}  {r[1]:30s}  {r[2] or ''}")
print(f"  TOTAL: {len(rows)}")

print("\n=== external_identifiers breakdown ===")
rows = c.execute("SELECT authority, COUNT(*) FROM external_identifiers GROUP BY authority ORDER BY authority").fetchall()
for r in rows:
    print(f"  {r[0]:15s}  {r[1]}")

print("\n=== references_ ===")
rows = c.execute("SELECT ref_type, title FROM references_ ORDER BY title").fetchall()
for r in rows:
    print(f"  [{r[0]}] {r[1]}")

# Check compositions completeness
print("\n=== compositions check ===")
no_comp = c.execute("SELECT mineral_id FROM minerals WHERE mineral_id NOT IN (SELECT mineral_id FROM compositions)").fetchall()
print(f"  Minerals without compositions: {len(no_comp)}  {[r[0] for r in no_comp]}")

# Check empty tables
print("\n=== Empty tables ===")
tables = c.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
for t in tables:
    cnt = c.execute(f"SELECT COUNT(*) FROM [{t[0]}]").fetchone()[0]
    if cnt == 0:
        print(f"  {t[0]}")

conn.close()
