import sqlite3
c = sqlite3.connect(r'C:\rje\dev\atomiclithosphere\data\atomiclithosphere.db')
for t in ['minerals','compositions','crystal_structures','mineral_associations','rock_minerals','external_identifiers','references_','mineral_references']:
    n = c.execute(f'SELECT count(*) FROM {t}').fetchone()[0]
    print(f'  {t:30s} {n}')
c.close()
