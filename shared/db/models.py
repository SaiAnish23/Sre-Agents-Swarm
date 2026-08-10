"""
SQLAlchemy ORM models for the agent incident store.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Incident(Base):
    __tablename__ = "incidents"

    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="detecting",
    )
    severity: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="medium",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    state_entered_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow,
    )
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    closed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    diagnosis: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    diagnosis_confidence: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    root_cause_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    root_cause_service: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    runbook_id: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    remediation_actions: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    auto_resolved: Mapped[bool] = mapped_column(Boolean, default=False)
    escalation_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    resolution_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    postmortem: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    timeline: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)

    anomalies: Mapped[list["Anomaly"]] = relationship(
        "Anomaly", back_populates="incident", cascade="all, delete-orphan"
    )

    @property
    def duration_seconds(self) -> Optional[float]:
        end = self.resolved_at or datetime.now(timezone.utc)
        start = self.created_at
        if start and start.tzinfo is None and end.tzinfo is not None:
            start = start.replace(tzinfo=timezone.utc)
        return (end - start).total_seconds()

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "status": self.status,
            "severity": self.severity,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "state_entered_at": self.state_entered_at.isoformat(),
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
            "diagnosis": self.diagnosis,
            "diagnosis_confidence": self.diagnosis_confidence,
            "root_cause_category": self.root_cause_category,
            "root_cause_service": self.root_cause_service,
            "runbook_id": self.runbook_id,
            "auto_resolved": self.auto_resolved,
            "escalation_reason": self.escalation_reason,
            "resolution_summary": self.resolution_summary,
            "duration_seconds": self.duration_seconds,
        }


class Anomaly(Base):
    __tablename__ = "anomalies"

    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    incident_id: Mapped[Optional[str]] = mapped_column(
        UUID(as_uuid=False), ForeignKey("incidents.id", ondelete="SET NULL"), nullable=True
    )
    metric: Mapped[str] = mapped_column(String(200), nullable=False)
    service: Mapped[str] = mapped_column(String(100), nullable=False)
    severity: Mapped[str] = mapped_column(String(20), nullable=False)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    value: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    threshold: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    z_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    raw_payload: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    labels: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    detected_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    fingerprint: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)

    incident: Mapped[Optional["Incident"]] = relationship("Incident", back_populates="anomalies")


class AgentHeartbeat(Base):
    __tablename__ = "agent_heartbeats"

    agent_id: Mapped[str] = mapped_column(
        String(200),
        primary_key=True,
    )
    agent_type: Mapped[str] = mapped_column(String(100), nullable=False)
    hostname: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    version: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="healthy")
    last_seen_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    metrics: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
