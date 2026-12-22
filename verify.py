"""Reproduce the observed schedules. Exit 1 for any failed candidate."""
import importlib, sqlite3 as sql, tempfile, sys
from contextlib import closing
from pathlib import Path
assert __debug__, "Run without -O"
schema = """CREATE TABLE consent(photo TEXT,album TEXT,allowed INTEGER,version INTEGER,PRIMARY KEY(photo,album));
CREATE TABLE visible(photo TEXT,album TEXT,PRIMARY KEY(photo,album));
INSERT INTO consent VALUES ('P','A',1,1);"""
class Hook:
    def execute(self, statement, *params):
        if statement.lstrip().upper().startswith('INSERT'):
            self.before()
        return super().execute(statement,*params)
class Cursor(Hook,sql.Cursor):
    def before(self):
        self.connection.before()
class Connection(Hook,sql.Connection):
    def cursor(self):
        return super().cursor(factory=Cursor)
def trial(module,case,path):
    with closing(sql.connect(path,timeout=0,factory=Connection)) as db, closing(sql.connect(path,timeout=0)) as writer, closing(sql.connect(path,timeout=0)) as observer:
        db.executescript(schema)
        for _ in range(2):
            assert db.execute('SELECT allowed FROM consent').fetchone()==(1,)
        events=[]
        def withdraw():
            with writer:
                writer.execute('UPDATE consent SET allowed=0,version=2')
            assert observer.execute('SELECT allowed FROM consent').fetchone()==(0,)
            events.append('withdrawal committed')
        def before():
            if case=='interleave':
                try: withdraw()
                except sql.OperationalError as ex:
                    if ex.sqlite_errorcode != sql.SQLITE_BUSY: raise
                    events.append('writer busy')
        db.before=before
        pair=('P','A')
        if case=='withdraw': withdraw()
        if case=='version':
            with writer: writer.execute('UPDATE consent SET version=2')
        if case=='album': pair=('P','B')
        if case=='photo': pair=('Q','A')
        if case=='duplicate':
            with writer: writer.execute("INSERT INTO visible VALUES('P','A')")
        if case=='busy': writer.execute('BEGIN IMMEDIATE')
        if case=='commit_error':
            db.set_authorizer(lambda op,arg,*rest: sql.SQLITE_DENY if op==sql.SQLITE_TRANSACTION and arg=='COMMIT' else sql.SQLITE_OK)
        try: result=module.publish(db,*pair)
        except sql.Error as ex:
            if case not in ('busy','commit_error'): raise
            events.append(ex.sqlite_errorname)
            result=False
        if case=='interleave': assert len(events)==1
        expected=case in ('allowed','version') or events==['writer busy']
        rows=observer.execute('SELECT * FROM visible').fetchall()
        ok=result is expected and rows==([('P','A')] if expected or case=='duplicate' else []) and not db.in_transaction
        print(module.__name__,case,events,'reported',result,'observed',rows,'PASS' if ok else 'FAIL')
        return ok
print(sys.version.split()[0],sql.sqlite_version)
failed=[]
for name in ['Lala','Ziggy','Morpheus','JetRose','Trinity','JetRoseB']:
    m=importlib.import_module(name)
    assert m.selftest() is not False
    print(name,'selftest PASS')
    for case in 'allowed version withdraw album photo duplicate busy commit_error interleave'.split():
        with tempfile.TemporaryDirectory() as d:
            if not trial(m,case,Path(d)/'test.db'): failed.append((name,case))
print('Failures:',failed)
sys.exit(bool(failed))
