"""Transactional, checksummed migrations for new and already-populated volumes."""
from pathlib import Path
import hashlib

def apply_migrations(conn, directory: Path):
    applied=[]
    with conn.transaction():
        conn.execute('SELECT pg_advisory_xact_lock(872413620)')
        conn.execute('CREATE TABLE IF NOT EXISTS dashboard_migrations (name text PRIMARY KEY, sha256 char(64) NOT NULL, applied_at timestamptz NOT NULL DEFAULT now())')
        for path in sorted(directory.glob('[0-9][0-9][0-9]_*.sql')):
            data=path.read_bytes();checksum=hashlib.sha256(data).hexdigest()
            old=conn.execute('SELECT sha256 FROM dashboard_migrations WHERE name=%s',(path.name,)).fetchone()
            if old:
                if old[0]!=checksum:raise ValueError('Applied migration changed: '+path.name)
                continue
            conn.execute(data.decode('utf-8'))
            conn.execute('INSERT INTO dashboard_migrations(name,sha256) VALUES(%s,%s)',(path.name,checksum))
            applied.append(path.name)
    return applied
