"""
sqlite3 - Full-Featured SQLite DB-API & Query Builder for X++ v0.5.0
"""

import csv as _csv
import json as _json
import sqlite3 as _sqlite
from . import XModule


class Connection:
    def __init__(self, database_path):
        self._conn = _sqlite.connect(database_path)
        self._cursor = self._conn.cursor()

    def execute(self, sql, params=None):
        if params is None:
            self._cursor.execute(sql)
        else:
            self._cursor.execute(sql, params)
        return self

    def executemany(self, sql, seq_of_params):
        self._cursor.executemany(sql, seq_of_params)
        return self

    def executescript(self, sql_script):
        self._cursor.executescript(sql_script)
        return self

    def fetchone(self):
        row = self._cursor.fetchone()
        return list(row) if row else None

    def fetchall(self):
        return [list(row) for row in self._cursor.fetchall()]

    def fetch_dicts(self):
        cols = [d[0] for d in (self._cursor.description or [])]
        return [dict(zip(cols, row)) for row in self._cursor.fetchall()]

    def tables(self):
        self.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        return [r[0] for r in self.fetchall()]

    def columns(self, table_name):
        self.execute(f"PRAGMA table_info({table_name})")
        return [r[1] for r in self.fetchall()]

    def create_table(self, table_name, schema_dict):
        cols = ", ".join(f"{k} {v}" for k, v in schema_dict.items())
        self.execute(f"CREATE TABLE IF NOT EXISTS {table_name} ({cols})")
        self.commit()
        return self

    def insert(self, table_name, data):
        cols = ", ".join(data.keys())
        placeholders = ", ".join(["?"] * len(data))
        self.execute(f"INSERT INTO {table_name} ({cols}) VALUES ({placeholders})", list(data.values()))
        self.commit()
        return self._cursor.lastrowid

    def select(self, table_name, where=None, params=None, limit=None):
        sql = f"SELECT * FROM {table_name}"
        if where:
            sql += f" WHERE {where}"
        if limit is not None:
            sql += f" LIMIT {int(limit)}"
        self.execute(sql, params)
        return self.fetch_dicts()

    def count(self, table_name, where=None, params=None):
        sql = f"SELECT COUNT(*) FROM {table_name}"
        if where:
            sql += f" WHERE {where}"
        self.execute(sql, params)
        row = self.fetchone()
        return row[0] if row else 0

    def to_json(self, table_name):
        return _json.dumps(self.select(table_name), indent=2, default=str)

    def to_csv(self, table_name, filepath):
        rows = self.select(table_name)
        if not rows:
            return
        with open(filepath, "w", encoding="utf-8", newline="") as f:
            w = _csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    def insert_many(self, table_name, rows):
        if not rows:
            return 0
        cols = list(rows[0].keys())
        placeholders = ", ".join(["?"] * len(cols))
        sql = f"INSERT INTO {table_name} ({', '.join(cols)}) VALUES ({placeholders})"
        self.executemany(sql, [[r.get(c) for c in cols] for r in rows])
        self.commit()
        return len(rows)

    def update(self, table_name, data, where=None, params=None):
        sets = ", ".join(f"{k}=?" for k in data.keys())
        vals = list(data.values()) + list(params or [])
        sql = f"UPDATE {table_name} SET {sets}" + (f" WHERE {where}" if where else "")
        self.execute(sql, vals)
        self.commit()
        return self._cursor.rowcount

    def delete(self, table_name, where=None, params=None):
        sql = f"DELETE FROM {table_name}" + (f" WHERE {where}" if where else "")
        self.execute(sql, params)
        self.commit()
        return self._cursor.rowcount

    def transaction(self):
        conn = self
        class _Tx:
            def __enter__(self): return conn
            def __exit__(self, exc_type, exc_val, exc_tb):
                if exc_type: conn.rollback()
                else: conn.commit()
        return _Tx()

    def drop_table(self, table_name):
        self.execute(f"DROP TABLE IF EXISTS {table_name}")
        self.commit()
        return self

    def upsert(self, table_name, data, conflict_col="id"):
        cols = list(data.keys())
        placeholders = ", ".join(["?"] * len(cols))
        updates = ", ".join(f"{c}=excluded.{c}" for c in cols if c != conflict_col)
        sql = f"INSERT INTO {table_name} ({', '.join(cols)}) VALUES ({placeholders}) ON CONFLICT({conflict_col}) DO UPDATE SET {updates}"
        self.execute(sql, [data[c] for c in cols])
        self.commit()
        return self._cursor.lastrowid

    def vacuum(self):
        self.execute("VACUUM")
        return self

    def pragma(self, key):
        self.execute(f"PRAGMA {key}")
        return self.fetchall()

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()


def connect(database_path=":memory:"):
    return Connection(database_path)


def execute(conn_or_cur, sql, params=None):
    if hasattr(conn_or_cur, "execute"):
        return conn_or_cur.execute(sql, params)
    return None


def fetchall(conn_or_cur):
    if hasattr(conn_or_cur, "fetchall"):
        return conn_or_cur.fetchall()
    return []


def fetchone(conn_or_cur):
    if hasattr(conn_or_cur, "fetchone"):
        return conn_or_cur.fetchone()
    return None


EXPORT = XModule(
    "sqlite3",
    connect=connect, Connection=Connection, execute=execute, fetchall=fetchall, fetchone=fetchone,
)
