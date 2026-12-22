# WEDDING 001 CODE A | Ziggy | Original standalone Python 3.11 sqlite3 code; no borrowed code/legal clearance claimed.
# Limitation: Single-process SQLite only; fails closed on busy/locked DBs or concurrent external writers.
import sqlite3

def publish(db: sqlite3.Connection, photo: str, album: str) -> bool:
    try:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT allowed FROM consent WHERE photo=? AND album=?", (photo, album)).fetchone()
        if not row or row[0] != 1:
            db.rollback()
            return False
        cur = db.execute("INSERT OR IGNORE INTO visible(photo, album) VALUES (?, ?)", (photo, album))
        db.commit()
        return cur.rowcount == 1
    except Exception:
        try: db.rollback()
        except Exception: pass
        return False

def selftest() -> None:
    db = sqlite3.connect(":memory:")
    db.executescript("CREATE TABLE consent(photo TEXT,album TEXT,allowed INTEGER,version INTEGER,PRIMARY KEY(photo,album));"
                     "CREATE TABLE visible(photo TEXT,album TEXT,PRIMARY KEY(photo,album));")
    db.execute("INSERT INTO consent VALUES('p1','a1',1,2),('p2','a1',0,2)")
    db.commit()
    assert publish(db, "p1", "a1") is True and publish(db, "p1", "a1") is False  # version 2 allowed=1, then duplicate
    assert publish(db, "p2", "a1") is False and publish(db, "p3", "a1") is False  # withdrawn and unknown
    assert db.execute("SELECT COUNT(*) FROM visible").fetchone()[0] == 1

if __name__ == "__main__":
    selftest()
