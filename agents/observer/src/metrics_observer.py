import asyncio
import httpx
import structlog
from typing import Dict, Any

from agents.observer.src.deduplicator import AlertDeduplicator
from agents.observer.src.detector import AnomalyDetector
from shared.agents.base import BaseAgent
from shared.messaging.schema import AgentMessage

logger = structlog.get_logger(__name__)


class MetricsObserver(BaseAgent):
    agent_type = "observer.metrics"

    def __init__(self, nats_url: str, prometheus_url: str = "http://prometheus:9090"):
        super().__init__(nats_url=nats_url)
        self.prometheus_url = prometheus_url
        self.detector = AnomalyDetector(min_data_points=3, window_size=12)
        self.deduplicator = AlertDeduplicator(window_seconds=300, max_per_window=1)
        self.http_client = httpx.AsyncClient(timeout=5.0)

        self.queries = [
            {
                "name": "cpu_usage",
                "promql": 'sum(rate(container_cpu_usage_seconds_total{container=~".+-svc|.*-worker"}[1m])) by (container)',
                "config": {
                    "threshold_type": "static",
                    "severity_map": {"critical": 1.5, "warning": 1.0}
                }
            },
            {
                "name": "error_rate",
                "promql": 'sum(rate(http_requests_total{status=~"5.."}[1m])) by (job) / sum(rate(http_requests_total[1m])) by (job)',
                "config": {
                    "threshold_type": "static",
                    "severity_map": {"critical": 0.05, "warning": 0.01}
                }
            }
        ]

    async def setup(self):
        logger.info("MetricsObserver setup complete", prometheus_url=self.prometheus_url)

    async def run_loop(self):
        await self.poll_metrics()
        await asyncio.sleep(15)

    async def teardown(self):
        await self.http_client.aclose()
        logger.info("MetricsObserver shutting down")

    async def poll_metrics(self):
        for q in self.queries:
            try:
                response = await self.http_client.get(
                    f"{self.prometheus_url}/api/v1/query",
                    params={"query": q["promql"]}
                )
                response.raise_for_status()
                data = response.json()
                
                if data.get("status") != "success":
                    continue

                results = data.get("data", {}).get("result", [])
                for r in results:
                    labels = r.get("metric", {})
                    service = labels.get("job") or labels.get("container") or "unknown"
                    val_str = r.get("value", [0, "0"])[1]
                    if val_str == "NaN":
                        continue
                    value = float(val_str)
                    anomalies = self.detector.evaluate(
                        metric_name=q["name"],
                        service=service,
                        value=value,
                        config=q["config"],
                        labels=labels,
                    )
                    for anomaly in anomalies:
                        if not self.deduplicator.is_duplicate(anomaly):
                            await self.publish_anomaly(anomaly)
            except Exception as e:
                logger.error("Error in poll_metrics", error=str(e))

    async def publish_anomaly(self, anomaly):
        payload = anomaly.to_dict()
        msg = AgentMessage(
            source_agent=self.agent_id,
            message_type="anomaly_detected",
            payload=payload
        )
        await self.nats.publish("agents.observer.anomalies", msg)
        self._increment_processed(1)
