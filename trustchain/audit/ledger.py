"""Append-only local SQLite ledger with a verifiable SHA-256 event chain."""
from __future__ import annotations
import hashlib
import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from ..models import AuditEvent

GENESIS = "0" * 64


def canonical(obj: Any) -> str:
    if isinstance(obj, datetime): return obj.astimezone(timezone.utc).isoformat()
    if hasattr(obj, "model_dump"): return canonical(obj.model_dump(mode="json"))
    if isinstance(obj, dict): return "{" + ",".join(json.dumps(str(k))+":"+canonical(obj[k]) for k in sorted(obj)) + "}"
    if isinstance(obj, (list, tuple)): return "[" + ",".join(canonical(v) for v in obj) + "]"
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


class AuditLedger:
    def __init__(self, path: str | Path = ":memory:") -> None:
        self.db = sqlite3.connect(str(path), check_same_thread=False)
        self.db.execute("CREATE TABLE IF NOT EXISTS events (sequence INTEGER PRIMARY KEY AUTOINCREMENT, event_json TEXT NOT NULL)")
        self.db.commit()

    def append(self, event_type: str, incident_id: str, payload: dict[str, Any]) -> AuditEvent:
        events = self.events()
        previous = events[-1].current_hash if events else GENESIS
        body = {"event_id": str(uuid.uuid4()), "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                "event_type": event_type, "incident_id": incident_id, "payload": payload, "previous_hash": previous}
        digest = hashlib.sha256((previous + canonical(body)).encode("utf-8")).hexdigest()
        event = AuditEvent(**body, current_hash=digest)
        self.db.execute("INSERT INTO events(event_json) VALUES (?)", (canonical(event.model_dump(mode="json")),))
        self.db.commit()
        return event

    def events(self) -> list[AuditEvent]:
        rows = self.db.execute("SELECT event_json FROM events ORDER BY sequence").fetchall()
        return [AuditEvent.model_validate_json(row[0]) for row in rows]

    def verify(self) -> tuple[bool, str]:
        previous = GENESIS
        rows = self.db.execute("SELECT sequence, event_json FROM events ORDER BY sequence").fetchall()
        last_issued = self.db.execute("SELECT seq FROM sqlite_sequence WHERE name='events'").fetchone()
        if rows and [seq for seq, _ in rows] != list(range(1, rows[-1][0] + 1)):
            return False, "One or more audit events are missing from the ledger."
        if last_issued and last_issued[0] != (rows[-1][0] if rows else 0):
            return False, "The audit ledger is missing its most recent event(s)."
        for n, (_, raw) in enumerate(rows, 1):
            event = AuditEvent.model_validate_json(raw)
            if event.previous_hash != previous:
                return False, f"Broken previous-hash link at event {n}."
            body = event.model_dump(mode="json"); body.pop("current_hash")
            expected = hashlib.sha256((previous + canonical(body)).encode("utf-8")).hexdigest()
            if event.current_hash != expected:
                return False, f"Event {n} has been modified or is corrupt."
            previous = event.current_hash
        return True, f"Verified {len(rows)} events."

    def close(self) -> None: self.db.close()
