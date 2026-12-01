"""Alerting for pipeline problems.

Every alert is printed and written to the warehouse (raw.alert_log). If the environment
variable TEAMS_WEBHOOK_URL is set, it is also posted to a Microsoft Teams channel via an
incoming webhook, so the data team hears about a failed load before a leader opens a
stale dashboard.

Alert messages never contain row-level data (no PHI), only counts, file names and column
names.
"""
from __future__ import annotations

import json
import os
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone

ICON = {"ERROR": "[ERROR]", "WARN": "[WARN]", "INFO": "[INFO]"}


@dataclass
class Alert:
    level: str          # ERROR stops the file; WARN loads but flags it
    check: str          # schema_drift | freshness | row_count | load_failure
    source: str
    entity: str
    message: str
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class AlertSink:
    def __init__(self):
        self.alerts: list[Alert] = []
        self.webhook = os.getenv("TEAMS_WEBHOOK_URL")

    def raise_(self, level: str, check: str, source: str, entity: str, message: str):
        a = Alert(level, check, source, entity, message)
        self.alerts.append(a)
        print(f"  {ICON.get(level, level)} {check}: {source}.{entity}: {message}")
        if self.webhook:
            self._post_teams(a)

    def _post_teams(self, a: Alert):
        body = {"text": f"**{a.level}** data pipeline {a.check}: `{a.source}.{a.entity}`: {a.message}"}
        req = urllib.request.Request(self.webhook, data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        try:
            urllib.request.urlopen(req, timeout=10)
        except Exception as exc:  # alerting must never crash the load
            print(f"  (could not post to Teams: {exc})")

    @property
    def has_errors(self) -> bool:
        return any(a.level == "ERROR" for a in self.alerts)
