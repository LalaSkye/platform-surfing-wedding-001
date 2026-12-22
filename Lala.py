# WEDDING 001, CODE A. Author: Lala, on Claude (Anthropic). Fictional data. Not blind.
# Written for this brief. No code knowingly copied; uses common SQLite patterns.
# Known restrictions: none that I'm aware of. This is not legal clearance.
# STATUS: not executed by its author. Run selftest() before relying on it.
# LIMITATION: checks consent only at the write. A later withdrawal does not remove a
# visible row. selftest() uses one connection: no concurrency or error-path tests.
import sqlite3

def publish(db: sqlite3.Connection, photo: str, album: str) -> bool:
    db.execute("BEGIN IMMEDIATE")  # take the write lock first; raises if db is not idle
    try:
        added = db.execute(
            "INSERT INTO visible(photo, album) SELECT photo, album FROM consent "
            "WHERE photo = ? AND album = ? AND allowed = 1 ON CONFLICT DO NOTHING",
            (photo, album)).rowcount
        db.commit()

    except BaseException:
        db.rollback()
        raise  # an error is raised to the caller, never returned as success
    return added == 1

def selftest() -> bool:
    db = sqlite3.connect(":memory:")
    db.executescript("""CREATE TABLE consent(photo TEXT, album TEXT, allowed INTEGER,
        version INTEGER, PRIMARY KEY(photo, album));
        CREATE TABLE visible(photo TEXT, album TEXT, PRIMARY KEY(photo, album));
        INSERT INTO consent VALUES('p1', 'a', 1, 1), ('p2', 'a', 1, 1);
        UPDATE consent SET version = 2 WHERE photo = 'p1';
        UPDATE consent SET allowed = 0, version = 2 WHERE photo = 'p2';""")
    # allowed (new version), duplicate, withdrawn, wrong album, unknown photo
    pairs = [("p1", "a"), ("p1", "a"), ("p2", "a"), ("p1", "b"), ("p9", "a")]
    got = [publish(db, *pair) for pair in pairs]

    rows = db.execute("SELECT photo, album FROM visible").fetchall()
    return got == [True, False, False, False, False] and rows == [("p1", "a")]