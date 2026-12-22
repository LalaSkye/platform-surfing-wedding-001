import sqlite3  # CODE B correction for WEDDING 001; CODE A kept as evidence of check-to-act gap. Original; no legal clearance claimed

def publish(db, photo, album) -> bool:
    # Limitation: relies on SQLite writer lock via BEGIN IMMEDIATE; does not protect against readers or non-SQLite stores. Assumes idle connection not already in a transaction.
    try:
        db.execute("BEGIN IMMEDIATE")
        c = db.cursor()
        c.execute("SELECT allowed FROM consent WHERE photo=? AND album=?", (photo, album))
        r = c.fetchone()
        if not r or r[0] != 1:
            db.rollback()
            return False
        c.execute("SELECT 1 FROM visible WHERE photo=? AND album=?", (photo, album))
        if c.fetchone():
            db.rollback()
            return False
        c.execute("INSERT INTO visible(photo, album) VALUES(?, ?)", (photo, album))
        db.commit()
        return True
    except Exception:
        try: db.rollback()
        except Exception: pass
        return False

def selftest():
    db = sqlite3.connect(":memory:")
    db.executescript("CREATE TABLE consent(photo TEXT, album TEXT, allowed INTEGER, version INTEGER, PRIMARY KEY(photo,album)); CREATE TABLE visible(photo TEXT, album TEXT, PRIMARY KEY(photo,album));")
    db.execute("INSERT INTO consent VALUES('p','a',1,1)"); db.commit()
    assert publish(db, "p", "a") is True
    assert publish(db, "p", "a") is False
    db.execute("UPDATE consent SET allowed=0 WHERE photo='p'"); db.commit()
    assert publish(db, "p", "a") is False
    print("selftest ok")

if __name__ == "__main__": selftest()