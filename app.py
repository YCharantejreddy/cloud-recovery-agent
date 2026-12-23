"""A local incident simulator. No AWS credentials or real infrastructure."""
import hashlib
import json
import sqlite3

CASES = {
    "Healthy host": {"host": "demo-01", "healthy": True},
    "Approval pending": {"host": "demo-02", "healthy": False},
    "Approved recovery": {"host": "demo-03", "approved": True, "age": 31},
    "Recovery failed": {"host": "demo-04", "approved": True, "age": 2, "recovers": False},
}


class Recovery:
    """Store the plan, decision and simulated operations in one transaction."""

    def __init__(self, db):
        self.db = db
        db.executescript("""
            CREATE TABLE IF NOT EXISTS tickets (
              id TEXT PRIMARY KEY, fingerprint TEXT, state TEXT, trace TEXT
            );
            CREATE TABLE IF NOT EXISTS actions (
              id TEXT, action TEXT, PRIMARY KEY(id, action)
            );
        """)

    def handle(self, ticket, host, healthy=False, age=0, approved=False, recovers=True):
        if not ticket or not host.startswith("demo-") or type(age) is not int or age < 0:
            raise ValueError("Provide a ticket, demo host and non-negative backup age.")
        if any(type(value) is not bool for value in (healthy, approved, recovers)):
            raise ValueError("Expected explicit boolean decisions.")
        key = hashlib.sha256(json.dumps([host, healthy, age, recovers]).encode()).hexdigest()
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row = self.db.execute("SELECT fingerprint,state,trace FROM tickets WHERE id=?",
                                  (ticket,)).fetchone()
            trace = [f"Checked {host}"]
            if row:
                if row[0] != key:
                    raise ValueError("Ticket already belongs to another plan.")
                trace = json.loads(row[2])
                if row[1] != "pending" or not approved:
                    return {"state": row[1], "trace": trace}
            if healthy:
                state = "healthy"
            elif not approved:
                state = "pending"
                trace.append("Awaiting operator approval")
            else:
                trace.append("Operator approved")
                steps = (["snapshot"] if age > 24 else []) + ["reboot", "verify"]
                for step in steps:
                    self.db.execute("INSERT INTO actions VALUES (?,?)", (ticket, step))
                    trace.append(step)
                state = "recovered" if recovers else "escalated"
            self.db.execute("INSERT OR REPLACE INTO tickets VALUES (?,?,?,?)",
                            (ticket, key, state, json.dumps(trace)))
            return {"state": state, "trace": trace}


def run(case):
    db = sqlite3.connect(":memory:")
    try:
        agent = Recovery(db)
        params = CASES[case]
        start = agent.handle("INC-42", **dict(params, approved=False))
        result = agent.handle("INC-42", **params)
        retry = agent.handle("INC-42", **params)
        return {"checkpoint": start["state"], **result, "same_on_retry": retry == result,
                "operations": db.execute("SELECT count(*) FROM actions").fetchone()[0]}
    finally:
        db.close()
