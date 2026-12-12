import sqlite3
from contextlib import closing
from pathlib import Path
from datetime import datetime


class History:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('CREATE TABLE IF NOT EXISTS calculations (id INTEGER PRIMARY KEY, expression TEXT NOT NULL, result REAL NOT NULL, mode TEXT NOT NULL, created_at TEXT NOT NULL)')

    def add(self, expression, result, mode):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('INSERT INTO calculations (expression, result, mode, created_at) VALUES (?, ?, ?, ?)', (expression, result, mode, datetime.now().astimezone().isoformat(timespec='seconds')))

    def recent(self, limit=100):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute('SELECT expression, result, mode, created_at FROM calculations ORDER BY id DESC LIMIT ?', (limit,)).fetchall()

    def clear(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('DELETE FROM calculations')

    def all(self):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute("SELECT expression, result, mode, created_at FROM calculations ORDER BY id DESC").fetchall()
