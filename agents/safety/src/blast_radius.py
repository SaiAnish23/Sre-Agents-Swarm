"""
BlastRadiusCalculator — evaluates potential blast radius impact of remediation actions.
"""

import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


class BlastRadiusCalculator:
    def calculate(self, action: Dict[str, Any]) -> Dict[str, Any]:
        params = action.get("params", {})
        target = params.get("target", "unknown")

        if target in ["postgres-orders", "nats", "redis"]:
            risk_level = "critical"
            impact_score = 1.0
        else:
            risk_level = "medium"
            impact_score = 0.3

        return {
            "risk_level": risk_level,
            "affected_services": [target],
            "impact_score": impact_score,
            "reason": f"Evaluated blast radius for target {target}"
        }
