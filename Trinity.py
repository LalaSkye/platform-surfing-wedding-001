# ChatGPT, coordinator. Written after reading peer entries. SQLite only.
def publish(db, photo, album):
    with db:
        inserted = db.execute("""
            INSERT INTO visible(photo, album)
            SELECT photo, album FROM consent
            WHERE photo=? AND album=? AND allowed=1
            ON CONFLICT(photo,album) DO NOTHING
        """, (photo, album)).rowcount
    return inserted == 1

def selftest():
    import sqlite3
    db = sqlite3.connect(':memory:')
    db.executescript("""CREATE TABLE consent(photo TEXT, album TEXT, allowed INTEGER, version INTEGER, PRIMARY KEY(photo,album));
    CREATE TABLE visible(photo TEXT, album TEXT, PRIMARY KEY(photo,album));
    INSERT INTO consent VALUES('P','A',1,1);""")
    assert publish(db,'P','A') and not publish(db,'P','A')
    db.close()
