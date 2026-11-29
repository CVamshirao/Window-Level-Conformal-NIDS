import sqlite3

con = sqlite3.connect(r'C:\Users\vamshi rao\.omniroute\storage.sqlite')
cur = con.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
for row in cur.fetchall():
    print('TABLE:', row[0])

# Check providers table if it exists
for tbl in ['providers', 'endpoints', 'configs', 'settings', 'combos', 'routes']:
    try:
        cur.execute(f"SELECT * FROM {tbl} LIMIT 3")
        print(f"\n--- {tbl} ---")
        for r in cur.fetchall():
            print(r)
    except Exception as e:
        pass
