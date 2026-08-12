"""
HypothesisGenerator — uses LLMs to generate Root Cause Analysis.
"""

import json
import logging
import os
from typing import Any, Dict, Tuple

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = """
You are an elite SRE Root Cause Analysis (RCA) engine. You will be provided
with context about an active production incident, including detected anomalies,
recent logs, and basic metrics for the affected services.

Analyse the context to determine the likely root cause.
Return ONLY valid JSON with the following structure:
{
    "root_cause_service": "name of service",
    "root_cause_category": "database|network|application_error|resource_exhaustion|unknown",
    "confidence": 85,
    "diagnosis_summary": "Short explanation of why this conclusion was reached",
    "recommended_runbook": "restart_service|scale_up|circuit_break|human_escalation",
    "reasoning": "Detailed chain-of-thought reasoning"
}
""".strip()


class HypothesisGenerator:
    def __init__(self, api_key: str | None = None, temperature: float = 0.2) -> None:
        self._temperature = temperature
        self._backend: str = "dummy"

        gemini_key = api_key or os.getenv("GEMINI_API_KEY")
        if gemini_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=gemini_key)
                model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
                self._gemini_client = genai.GenerativeModel(
                    model_name=model_name,
                    generation_config=genai.GenerationConfig(
                        response_mime_type="application/json",
                        temperature=temperature,
                    ),
                    system_instruction=_SYSTEM_PROMPT,
                )
                self._backend = "gemini"
                logger.info("HypothesisGenerator using Gemini backend")
            except Exception as e:
                logger.warning("Failed to initialize Gemini: %s", e)

    async def generate_hypothesis(
        self,
        incident_id: str,
        context: Dict[str, Any],
        temperature: float | None = None,
    ) -> Tuple[Dict[str, Any], int]:
        if self._backend == "gemini":
            import asyncio
            user_prompt = f"Incident ID: {incident_id}\nContext:\n{json.dumps(context, indent=2)}"
            try:
                response = await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: self._gemini_client.generate_content(user_prompt),
                )
                diagnosis = json.loads(response.text)
                confidence = int(diagnosis.get("confidence", 50))
                return diagnosis, confidence
            except Exception as e:
                logger.error("Gemini query failed: %s", e)

        return self._generate_dummy_hypothesis(context)

    def _generate_dummy_hypothesis(self, context: Dict[str, Any]) -> Tuple[Dict[str, Any], int]:
        service = context.get("service", "unknown-service")
        return {
            "root_cause_service": service,
            "root_cause_category": "application_error",
            "confidence": 75,
            "diagnosis_summary": f"Detected anomaly on service {service}",
            "recommended_runbook": "restart_service",
            "reasoning": "Heuristic fallback decision.",
        }, 75
