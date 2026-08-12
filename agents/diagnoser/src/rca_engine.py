import asyncio
import logging
from typing import Dict, Any

from shared.agents.base import BaseAgent
from shared.messaging.schema import AgentMessage
from shared.db.session import get_session
from shared.db.models import Incident

from agents.diagnoser.src.hypothesis_generator import HypothesisGenerator

logger = logging.getLogger(__name__)


class RCAEngine(BaseAgent):
    agent_type = "diagnoser.rca"

    def __init__(self, nats_url: str):
        super().__init__(nats_url=nats_url)
        self.hypothesis_gen = HypothesisGenerator()

    async def setup(self):
        await self.nats.subscribe(
            subject="agents.observer.anomalies",
            handler=self.handle_anomaly,
            durable="diagnoser_pool"
        )
        logger.info("RCAEngine setup complete and subscribed to anomalies.")

    async def run_loop(self):
        while True:
            await asyncio.sleep(60)

    async def teardown(self):
        logger.info("RCAEngine shutting down.")

    async def handle_anomaly(self, msg: AgentMessage):
        payload = msg.payload
        logger.info(f"Received anomaly from {msg.source_agent} for {payload.get('service')}")
        self._increment_processed(1)

        try:
            incident_id = msg.correlation_id
            diagnosis, confidence = await self.hypothesis_gen.generate_hypothesis(incident_id, payload)

            async with get_session() as session:
                db_incident = await session.get(Incident, incident_id)
                if db_incident:
                    db_incident.diagnosis = diagnosis
                    db_incident.diagnosis_confidence = confidence
                    db_incident.root_cause_category = diagnosis.get("root_cause_category")
                    db_incident.root_cause_service = diagnosis.get("root_cause_service")
                    db_incident.status = "diagnosing"
                    await session.commit()

            await self.publish_diagnosis(incident_id, diagnosis, confidence)
        except Exception as e:
            logger.exception(f"Error processing anomaly in RCAEngine: {e}")
            self._increment_errors(1)

    async def publish_diagnosis(self, incident_id: str, diagnosis: Dict[str, Any], confidence: int):
        payload = {
            "incident_id": incident_id,
            "diagnosis": diagnosis,
            "confidence": confidence
        }
        msg = AgentMessage(
            source_agent=self.agent_id,
            message_type="incident_diagnosed",
            payload=payload
        )
        await self.nats.publish("agents.diagnoser.results", msg)
        logger.info(f"Published diagnosis for Incident {incident_id}")
