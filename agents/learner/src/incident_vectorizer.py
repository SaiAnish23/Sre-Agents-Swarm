"""
IncidentVectorizer — indexes resolved incidents into vector storage for RAG retrieval.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


class IncidentVectorizer:
    def __init__(self) -> None:
        self._store: Dict[str, Dict[str, Any]] = {}

    def upsert(self, incident: Dict[str, Any]) -> None:
        incident_id = str(incident.get("incident_id", "unknown"))
        self._store[incident_id] = incident
        logger.info("Upserted incident %s into in-memory vector store", incident_id)

    def find_similar(self, query_incident: Dict[str, Any], n: int = 5) -> List[Dict[str, Any]]:
        category = query_incident.get("root_cause_category")
        results = []
        for inc_id, inc in self._store.items():
            if inc.get("root_cause_category") == category:
                results.append({"id": inc_id, "metadata": inc, "distance": 0.1})
        return results[:n]

    def count(self) -> int:
        return len(self._store)
