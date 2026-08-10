# SRE Agent Swarm (Sanjeevani)

An autonomous, self-healing multi-agent system that detects, diagnoses, and remediates infrastructure incidents in a microservices system.

## Project Structure
- `shared/`: Shared Python library containing settings, logging, database models, and messaging protocols.
- `agents/`: AI agents implementing specific SRE functions (Observer, Diagnoser, Remediator, Safety, Orchestrator, Learner).
- `services/`: Playground microservices simulating real-world workloads and faults.
- `dashboard/`: Dashboard frontend & API layer for tracking incident status.

## Phase 1: Shared Core & Models
This phase initiates the project by establishing:
- Shared configuration using `pydantic-settings`.
- Structured logging using `structlog`.
- NATS JetStream messaging schema & subject definitions.
- PostgreSQL database models via SQLAlchemy.
