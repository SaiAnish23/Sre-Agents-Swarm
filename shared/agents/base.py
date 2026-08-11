"""
BaseAgent — abstract base class for all SRE agents.
"""

from __future__ import annotations

import abc
import asyncio
import logging
import signal
import socket
import uuid
from datetime import datetime, timezone

from shared.config.settings import settings
from shared.logging.logger import bind_context, get_logger
from shared.messaging.nats_client import NATSClient, build_message
from shared.messaging.subjects import AGENT_HEARTBEAT

logger = get_logger(__name__)


class BaseAgent(abc.ABC):
    agent_type: str = "agent.base"

    def __init__(
        self,
        nats_url: str | None = None,
        heartbeat_interval: int | None = None,
        nats_connect_timeout: int | None = None,
    ) -> None:
        self.agent_id = f"{self.agent_type}.{socket.gethostname()}.{uuid.uuid4().hex[:8]}"
        self.nats_url = nats_url or settings.nats_url
        self.heartbeat_interval = heartbeat_interval or settings.agent_heartbeat_interval_seconds
        self.nats_connect_timeout = nats_connect_timeout or getattr(
            settings, "nats_connect_timeout_seconds", 10
        )

        self.nats: NATSClient = NATSClient(url=self.nats_url)
        self._running: bool = False
        self._start_time: datetime = datetime.now(timezone.utc)
        self._messages_processed: int = 0
        self._errors: int = 0

        bind_context(agent_id=self.agent_id, agent_type=self.agent_type)
        self._log = get_logger(self.agent_id)

    async def start(self) -> None:
        self._log.info("Agent starting", version="0.1.0")

        loop = asyncio.get_running_loop()
        for sig in (signal.SIGINT, signal.SIGTERM):
            try:
                loop.add_signal_handler(sig, lambda: asyncio.create_task(self.stop()))
            except NotImplementedError:
                # Windows doesn't support add_signal_handler fully
                pass

        try:
            await asyncio.wait_for(
                self.nats.connect(),
                timeout=self.nats_connect_timeout,
            )
        except asyncio.TimeoutError:
            raise RuntimeError(
                f"NATS connect timeout after {self.nats_connect_timeout}s (url={self.nats_url})"
            )
        self._log.info("NATS connected")

        await self.setup()
        self._log.info("Agent setup complete")

        self._running = True
        heartbeat_task = asyncio.create_task(self._heartbeat_loop())

        try:
            while self._running:
                try:
                    await self.run_loop()
                except Exception as exc:
                    self._errors += 1
                    self._log.error("run_loop error", error=str(exc), exc_info=True)
                    await asyncio.sleep(5)
        finally:
            heartbeat_task.cancel()
            await asyncio.gather(heartbeat_task, return_exceptions=True)
            await self.teardown()
            await self.nats.close()
            self._log.info("Agent stopped cleanly")

    async def stop(self) -> None:
        self._log.info("Stop signal received")
        self._running = False

    @abc.abstractmethod
    async def setup(self) -> None:
        ...

    @abc.abstractmethod
    async def run_loop(self) -> None:
        ...

    @abc.abstractmethod
    async def teardown(self) -> None:
        ...

    async def _heartbeat_loop(self) -> None:
        while self._running:
            try:
                await self._publish_heartbeat()
            except Exception as exc:
                self._log.warning("Heartbeat publish failed", error=str(exc))
            await asyncio.sleep(self.heartbeat_interval)

    async def _publish_heartbeat(self) -> None:
        uptime = (datetime.now(timezone.utc) - self._start_time).total_seconds()
        msg = build_message(
            source_agent=self.agent_id,
            target_agent="orchestrator",
            message_type="heartbeat",
            payload={
                "agent_id": self.agent_id,
                "agent_type": self.agent_type,
                "hostname": socket.gethostname(),
                "status": "healthy",
                "uptime_seconds": uptime,
                "messages_processed": self._messages_processed,
                "errors": self._errors,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
            priority=3,
            ttl_seconds=self.heartbeat_interval * 3,
        )
        await self.nats.publish(AGENT_HEARTBEAT, msg)
        self._log.debug("Heartbeat published", uptime_seconds=uptime)

    def _increment_processed(self, count: int = 1) -> None:
        self._messages_processed += count

    def _increment_errors(self, count: int = 1) -> None:
        self._errors += count
