import hashlib
from collections import defaultdict
from datetime import datetime, timezone
from typing import Dict, List

from .detector import AnomalyResult


class AlertDeduplicator:
    def __init__(self, window_seconds: int = 300, max_per_window: int = 1):
        self.window_seconds = window_seconds
        self.max_per_window = max_per_window
        self.seen: Dict[str, List[datetime]] = defaultdict(list)

    def fingerprint(self, anomaly: AnomalyResult) -> str:
        raw = f"{anomaly.metric}:{anomaly.service}:{anomaly.severity}"
        return hashlib.sha256(raw.encode()).hexdigest()[:16]

    def is_duplicate(self, anomaly: AnomalyResult) -> bool:
        fp = self.fingerprint(anomaly)
        now = datetime.now(timezone.utc)

        self.seen[fp] = [
            t for t in self.seen[fp] if (now - t).total_seconds() < self.window_seconds
        ]

        if len(self.seen[fp]) >= self.max_per_window:
            return True

        self.seen[fp].append(now)
        return False
