# Original code written for this task; no borrowed code, no third-party licence restrictions known. Legal clearance is not claimed.
import sqlite3

def publish(db, photo, album):
    try:
        # BEGIN IMMEDIATE takes the write lock, so consent cannot change between check and insert.
        db.execute("BEGIN IMMEDIATE")
        # Insert only if consent is currently allowed=1 for this exact pair.
        # INSERT OR IGNORE skips duplicates, so no existing row is changed.
        cur = db.execute(
            "INSERT OR IGNORE INTO visible(photo, album) "
            "SELECT photo, album FROM consent WHERE photo=? AND album=? AND allowed=1",
            (photo, album))
        added = cur.rowcount == 1
        if added:
            db.commit()
            return True
        db.rollback()
        return False
    except Exception:
        try:
            db.rollback()
        except Exception:
            pass
        return False  # Any error is reported as failure, never success.

def selftest():
    db = sqlite3.connect(":memory:", isolation_level=None)
    db.execute("CREATE TABLE consent(photo TEXT, album TEXT, allowed INTEGER, version INTEGER, PRIMARY KEY(photo,album))")
    db.execute("CREATE TABLE visible(photo TEXT, album TEXT, PRIMARY KEY(photo,album))")
    db.executemany("INSERT INTO consent VALUES(?,?,?,?)", [("a", "w", 1, 2), ("b", "w", 0, 1)])
    assert publish(db, "a", "w") is True       # allowed, version ignored
    assert publish(db, "a", "w") is False      # duplicate
    assert publish(db, "b", "w") is False      # withdrawn
    assert publish(db, "z", "w") is False      # unknown
    assert db.execute("SELECT COUNT(*) FROM visible").fetchone()[0] == 1

# Limitation: assumes an idle connection with isolation_level=None (autocommit); a connection already in a transaction returns False. Tested only on a tiny in-memory fictional schema, not under concurrent load.