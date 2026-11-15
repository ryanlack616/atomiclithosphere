import sqlite3
c = sqlite3.connect('data/atomiclithosphere.db')
print("=== mineral_references schema ===")
for r in c.execute("PRAGMA table_info(mineral_references)").fetchall():
    print(r)
print("\n=== references_ data ===")
for r in c.execute("SELECT reference_id, ref_type, title FROM references_").fetchall():
    print(r)
print("\n=== server.py files ===")
c.close()
