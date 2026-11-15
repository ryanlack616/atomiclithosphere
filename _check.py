"""Quick DB verification."""
import sqlite3, pathlib
DB = pathlib.Path(__file__).parent / "data" / "atomiclithosphere.db"
c = sqlite3.connect(str(DB))
rows = c.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
print(f"Tables: {len(rows)}")
for r in rows:
    count = c.execute(f"SELECT COUNT(*) FROM [{r[0]}]").fetchone()[0]
    if count > 0:
        print(f"  {r[0]}: {count} rows")
    else:
        print(f"  {r[0]}")
c.close()
