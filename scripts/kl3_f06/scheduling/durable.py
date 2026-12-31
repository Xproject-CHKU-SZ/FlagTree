"""Durable queue shared by the model scheduler and model-level retest CLI."""
import hashlib
import json
import sqlite3
import time
import uuid
from contextlib import contextmanager

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs(
    id TEXT PRIMARY KEY, sample TEXT NOT NULL, label TEXT NOT NULL,
    model TEXT NOT NULL, dtype TEXT NOT NULL, purpose TEXT NOT NULL,
    signature TEXT NOT NULL, mode TEXT NOT NULL, hosts TEXT NOT NULL,
    priority INTEGER NOT NULL, state TEXT NOT NULL, owner TEXT NOT NULL,
    host INTEGER, card INTEGER, attempts INTEGER NOT NULL DEFAULT 0,
    ready REAL NOT NULL DEFAULT 0, directory TEXT, detail TEXT, updated REAL NOT NULL);
CREATE TABLE IF NOT EXISTS events(
    seq INTEGER PRIMARY KEY, id TEXT NOT NULL, at REAL NOT NULL, state TEXT NOT NULL, detail TEXT);
CREATE TABLE IF NOT EXISTS flags(name TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS by_sample ON jobs(sample,state);
CREATE INDEX IF NOT EXISTS by_priority ON jobs(state,priority,ready);
CREATE UNIQUE INDEX IF NOT EXISTS lane ON jobs(host,card)
    WHERE state IN ('claimed','running');
CREATE UNIQUE INDEX IF NOT EXISTS active_sample ON jobs(sample)
    WHERE state IN ('claimed','running');
"""
STATES = ('claimed', 'running')
FINAL = ('passed', 'incomparable', 'below_floor', 'partial', 'failed', 'blocked', 'review')


def encode(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(',', ':'))


def fingerprint(value):
    return hashlib.sha256(encode(value).encode()).hexdigest()


class Queue:
    def __init__(self, path):
        self.db = sqlite3.connect(str(path), timeout=30, isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.execute('PRAGMA journal_mode=WAL')
        self.db.execute('PRAGMA synchronous=FULL')
        self.db.executescript(SCHEMA)

    @contextmanager
    def write(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            yield
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise

    def event(self, key, state, detail):
        self.db.execute('INSERT INTO events(id,at,state,detail) VALUES(?,?,?,?)',
                        (key, time.time(), state, encode(detail)))

    def job(self, key):
        row = self.db.execute('SELECT * FROM jobs WHERE id=?', (key,)).fetchone()
        if row is None:
            raise KeyError(key)
        return dict(row)

    def rows(self):
        return [dict(r) for r in self.db.execute('SELECT * FROM jobs ORDER BY priority DESC,rowid')]

    def insert(self, t, purpose, mode, signature, hosts, priority=0, owner='queue',
               state='waiting', detail=None, token=''):
        # Caller owns write transaction. Explicit replays may share inputs
        # but always use a separate request token and receipt directory.
        if not hosts and state != 'blocked':
            raise ValueError('No pinned input on any host')
        key = fingerprint([t['case'], purpose, mode, signature, token])
        record = (key, t['case'], 'm%03d-%s' % (t['index'], t['dtype']), t['model'],
                  t['dtype'], purpose, signature, mode, encode(sorted(set(hosts))),
                  priority, state, owner, encode(detail or {}), time.time())
        cursor = self.db.execute('''INSERT INTO jobs(id,sample,label,model,dtype,purpose,signature,mode,
                   hosts,priority,state,owner,detail,updated) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                   ON CONFLICT(id) DO NOTHING''', record)
        if cursor.rowcount:
            self.event(key, state, detail or {})
        return key

    def enqueue(self, t, mode, signature, hosts, force=False, request=None):
        with self.write():
            if not force:
                old = self.db.execute("""SELECT id,state FROM jobs WHERE sample=? AND signature=?
                    AND mode=? AND state IN ('waiting','claimed','running','delegated','passed')
                    ORDER BY rowid DESC LIMIT 1""", (t['case'], signature, mode)).fetchone()
                if old:
                    if old['state'] == 'waiting':
                        self.db.execute('UPDATE jobs SET priority=MAX(priority,100) WHERE id=?', (old['id'],))
                    return old['id'], 'existing'
            token = request or uuid.uuid4().hex
            k = self.insert(t, 'replay' if force else 'retest', mode, signature, hosts, 100, token=token)
            return k, self.job(k)['state']

    def halt(self, reason):
        with self.write():
            self.db.execute("INSERT OR IGNORE INTO flags VALUES('halt',?)", (encode(reason),))
            self.event('*', 'halt', reason)

    def halted(self):
        row = self.db.execute("SELECT value FROM flags WHERE name='halt'").fetchone()
        return json.loads(row[0]) if row else None

    def claim(self, host, card):
        with self.write():
            if self.halted() is not None:
                return
            if self.db.execute("""SELECT 1 FROM jobs WHERE host=? AND card=?
                    AND state IN ('claimed','running')""", (host, card)).fetchone():
                return
            rows = self.db.execute("""SELECT id,hosts FROM jobs j
                WHERE state='waiting' AND owner='queue' AND ready<=?
                AND NOT EXISTS(SELECT 1 FROM jobs p WHERE p.sample=j.sample AND
                    (p.state IN ('claimed','running','delegated') OR
                     (p.state='waiting' AND p.purpose='full' AND j.purpose!='full')))
                ORDER BY priority DESC,rowid""", (time.time(),))
            for row in rows:
                if host not in json.loads(row['hosts']):
                    continue
                key = row['id']
                self.db.execute("""UPDATE jobs SET state='claimed',attempts=attempts+1,host=?,card=?,
                    directory=NULL,updated=? WHERE id=?""", (host, card, time.time(), key))
                self.event(key, 'claimed', dict(host=host, card=card))
                return self.job(key)

    def update(self, key, old, state, detail, folder=None, delay=0):
        with self.write():
            item = self.job(key)
            if item['state'] not in old:
                raise RuntimeError((item['state'], old))
            if state not in (*FINAL, 'running', 'waiting', 'delegated'):
                raise ValueError(state)
            if state == 'waiting' and item['state'] == 'running':
                raise RuntimeError('Never resubmit a dispatched job without reconciling its receipt')
            self.db.execute("""UPDATE jobs SET state=?,detail=?,updated=?,ready=?,directory=COALESCE(?,directory)
                            WHERE id=?""", (state, encode(detail), time.time(), time.time()+delay, folder, key))
            self.event(key, state, detail)
