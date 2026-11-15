import sqlite3, json
c = sqlite3.connect('data/atomiclithosphere.db')
c.row_factory = sqlite3.Row

schema = c.execute("SELECT sql FROM sqlite_master WHERE name='specimens'").fetchone()
print("=== SCHEMA ===")
print(schema[0])

print("\n=== ROWS ===")
rows = c.execute("SELECT * FROM specimens").fetchall()
for r in rows:
    print(json.dumps(dict(r), indent=2))

print("\n=== LOCALITIES ===")
rows = c.execute("SELECT * FROM localities").fetchall()
for r in rows:
    print(json.dumps(dict(r), indent=2))
c.close()
