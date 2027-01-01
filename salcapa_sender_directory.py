"""Private, single-writer directory on the protected sender's persistent volume."""
from contextlib import closing
import hashlib
import hmac
import json
from salcapa_mail_store import open_store
import time

from cryptography.fernet import Fernet
from salcapa_graph_sender import address
from salcapa_library_mail import require


class Directory:
    def __init__(self, database, encryption_key, index_key, clock=time.time):
        require(isinstance(index_key, bytes) and len(index_key) == 32)
        self.key = index_key
        self.cipher = Fernet(encryption_key)
        self.clock, self.path = clock, database
        with closing(open_store(self.path)) as db:
            db.executescript("""
              CREATE TABLE IF NOT EXISTS destinations(
                scope TEXT, account TEXT, sealed BLOB, blocked INTEGER NOT NULL, pending_until INTEGER,
                PRIMARY KEY(scope,account));
              CREATE TABLE IF NOT EXISTS rate_events(
                subject TEXT NOT NULL, stamp INTEGER NOT NULL);
              CREATE INDEX IF NOT EXISTS rate_idx ON rate_events(subject,stamp);
              CREATE TABLE IF NOT EXISTS reservations(
                scope TEXT, account TEXT, expiry INTEGER NOT NULL, PRIMARY KEY(scope,account));
            """)

    def ref(self, *parts):
        return hmac.new(self.key, json.dumps(parts).encode(), hashlib.sha256).hexdigest()

    def reserve(self, scope, email, host):
        mail = address(email).lower()
        account = self.ref("account", scope, mail)
        now = int(self.clock())
        with closing(open_store(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("DELETE FROM rate_events WHERE stamp<=?", (now-3600,))
            db.execute("DELETE FROM reservations WHERE expiry<=?", (now,))
            db.execute("DELETE FROM destinations WHERE pending_until<=?", (now,))
            # Limits are shared across programs to prevent cross-program abuse.
            limits = [(self.ref("mail",mail),3),(self.ref("host",host),12),("total",60)]
            for subject, cap in limits:
                if db.execute("SELECT COUNT(*) FROM rate_events WHERE subject=?", (subject,)).fetchone()[0] >= cap:
                    return False
            if db.execute("INSERT OR IGNORE INTO reservations VALUES(?,?,?)",
                          (scope,account,now+30)).rowcount != 1:
                return False
            db.executemany("INSERT INTO rate_events VALUES(?,?)",[(subject,now) for subject,_ in limits])
            return True

    def consume_reservation(self, scope, email):
        mail = address(email).lower()
        account = self.ref("account", scope, mail)
        with closing(open_store(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("DELETE FROM reservations WHERE scope=? AND account=? AND expiry>?",
                          (scope,account,int(self.clock()))).rowcount != 1:
                return None
            # A blocked address cannot be re-enabled by requesting a link.
            db.execute("INSERT OR IGNORE INTO destinations VALUES(?,?,?,0,?)",
                       (scope,account,self.cipher.encrypt(mail.encode()),int(self.clock())+960))
            db.execute("UPDATE destinations SET pending_until=? WHERE scope=? AND account=? AND pending_until IS NOT NULL AND blocked=0",
                       (int(self.clock())+960,scope,account))
            return account if db.execute("SELECT 1 FROM destinations WHERE scope=? AND account=? AND blocked=0",
                                         (scope,account)).fetchone() else None

    def suppress(self, scope, account):
        with closing(open_store(self.path)) as db, db:
            db.execute("INSERT OR REPLACE INTO destinations VALUES(?,?,NULL,1,NULL)", (scope,account))

    def confirm(self, db, scope, account):
        return db.execute("UPDATE destinations SET pending_until=NULL WHERE scope=? AND account=? "
                          "AND blocked=0 AND (pending_until IS NULL OR pending_until>?)",
                          (scope,account,int(self.clock()))).rowcount == 1

    def purge_expired(self):
        with closing(open_store(self.path)) as db, db:
            return db.execute("DELETE FROM destinations WHERE pending_until<=?", (int(self.clock()),)).rowcount

    def allowed(self, scope, account):
        with closing(open_store(self.path)) as db:
            return bool(db.execute("SELECT 1 FROM destinations WHERE scope=? AND account=? AND blocked=0 AND pending_until IS NULL",
                                   (scope,account)).fetchone())

    def resolve(self, scope, account):
        with closing(open_store(self.path)) as db:
            row=db.execute("SELECT sealed FROM destinations WHERE scope=? AND account=? AND blocked=0 AND pending_until IS NULL",
                           (scope,account)).fetchone()
        require(row)
        mail=address(self.cipher.decrypt(row[0]).decode())
        require(hmac.compare_digest(self.ref("account",scope,mail), account))
        return mail

    def matches(self, scope, account, email):
        with closing(open_store(self.path)) as db:
            return (hmac.compare_digest(self.ref("account",scope,address(email).lower()), account)
                    and bool(db.execute("SELECT 1 FROM destinations WHERE scope=? AND account=? AND blocked=0 "
                                        "AND (pending_until IS NULL OR pending_until>?)",
                                        (scope,account,int(self.clock()))).fetchone()))
