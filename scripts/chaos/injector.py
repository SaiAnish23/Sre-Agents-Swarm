#!/usr/bin/env python3
"""
Chaos Injector Primitives for fault injection testing.
"""

from __future__ import annotations

import logging
from typing import Optional

logger = logging.getLogger(__name__)


def stress_cpu(name: str, cores: int = 2, duration_seconds: int = 60) -> None:
    logger.warning("[CHAOS SIMULATION] CPU stress injected on container '%s' (%d cores, %ds)", name, cores, duration_seconds)


def stress_memory(name: str, mb: int = 512, duration_seconds: int = 60) -> None:
    logger.warning("[CHAOS SIMULATION] Memory stress injected on container '%s' (%d MiB, %ds)", name, mb, duration_seconds)


def add_network_latency(name: str, latency_ms: int = 200) -> None:
    logger.warning("[CHAOS SIMULATION] Network latency of %dms injected on container '%s'", latency_ms, name)
