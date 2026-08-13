# 🚀 SRE Agent Swarm (Sanjeevani)

> **Self-Healing Infrastructure Agent Swarm** — A production-grade, multi-agent AI system that autonomously detects, diagnoses, and remediates infrastructure incidents in real time.

---

## 💡 System Overview & Architecture

The **SRE Agent Swarm** simulates a senior Site Reliability Engineering team working in tandem. When infrastructure anomalies occur across a microservices cluster (e.g. CPU spikes, memory leaks, high latency, or database connection pool exhaustion), the swarm coordinates to resolve the issue automatically or request human approval for high-risk actions.

### 🏗️ High-Level System Architecture

```
                                  +-----------------------+
                                  |      API Gateway      |
                                  |     (NGINX :8000)     |
                                  +-----------+-----------+
                                              |
               +------------------------------+------------------------------+
               |                              |                              |
       +-------v-------+              +-------v-------+              +-------v-------+
       |  User Service |              | Order Service |              |Payment Service|
       |    (FastAPI)  |              |    (Go/Gin)   |              |   (FastAPI)   |
       +-------+-------+              +-------+-------+              +-------+-------+
               |                              |                              |
               +------------------------------+------------------------------+
                                              |
                                   +----------v----------+
                                   |   NATS JetStream    |  <-- Event Message Bus
                                   |       :4222         |
                                   +----------+----------+
                                              |
  +-------------------------------------------+-------------------------------------------+
  |                                     AGENT SWARM                                       |
  |                                                                                       |
  |  +------------------+     +------------------+     +------------------+               |
  |  |  Observer Agent  | --> | Diagnoser Agent  | --> | Remediator Agent |               |
  |  | (Metrics/Probes) |     |  (Gemini LLM)    |     | (Runbook Exec)   |               |
  |  +------------------+     +------------------+     +--------+---------+               |
  |                                                             |                         |
  |                                                    +--------v---------+               |
  |                                                    |   Safety Agent   |               |
  |                                                    | (Blast Radius)   |               |
  |                                                    +--------+---------+               |
  |                                                             |                         |
  |  +------------------+                             +---------v--------+                |
  |  |  Learner Agent   | <-------------------------- |Orchestrator Agent|                |
  |  |  (Vector RAG)    |                             |  (Lifecycle FSM) |                |
  |  +------------------+                             +------------------+                |
  +---------------------------------------------------------------------------------------+
```

---

## 🤖 The Swarm: Agent Roles & Responsibilities

| Agent | Icon | Role & Responsibilities |
|-------|------|-------------------------|
| **Observer** | 👁️ | Continuously monitors metrics (Prometheus) & synthetic probes. Detects anomalies using static thresholds & z-score dynamic baselines. |
| **Diagnoser** | 🧠 | Gathers contextual logs, traces, and deployment states. Uses Google Gemini LLM reasoning to form a root cause hypothesis. |
| **Remediator** | 🛠️ | Matches diagnosis outputs to automated runbooks. Parameterizes and executes actions (e.g. container restarts, scaling). |
| **Safety** | 🛡️ | Computes topological blast radius across dependent services. Controls human-in-the-loop approval gates for high-risk actions. |
| **Orchestrator** | 🔄 | Manages the Incident Lifecycle Finite State Machine (FSM). Handles retries, state timeouts, and timeline construction. |
| **Learner** | 📚 | Indexes resolved incident post-mortems into a Vector Database for similarity search (RAG) during future incidents. |

---

## 🔄 Incident Lifecycle (FSM)

The Orchestrator governs every incident through an explicit state machine:

```
[detecting] ➔ [diagnosing] ➔ [proposing_remediation] ➔ [safety_review] ➔ [executing] ➔ [verifying] ➔ [resolved] ➔ [closed]
                                                            │
                                                     (High Risk Action)
                                                            ▼
                                               [pending_human_approval]
```

---

## 🛠️ Tech Stack

- **Core Engine:** Python 3.11+, Pydantic v2, SQLAlchemy (Async), Structlog
- **Message Bus:** NATS JetStream
- **AI & Reasoning:** Google Gemini API
- **Databases:** PostgreSQL (Incident store), Redis (Caching)
- **Containerization:** Docker & Docker Compose

---

## 🎬 How to Run & Present a Local Demo

### 1. Prerequisites
- [Docker & Docker Compose](https://docs.docker.com/get-docker/) installed.
- Python 3.11+ installed.
- A `GEMINI_API_KEY` for LLM-powered root cause analysis.

### 2. Setup Environment
```bash
cp .env.example .env
# Edit .env and set your GEMINI_API_KEY
```

### 3. Start Core Infrastructure & Setup NATS Streams
```bash
# 1. Spin up Postgres, Redis, and NATS JetStream
docker compose -f docker-compose.infrastructure.yml up -d

# 2. Bootstrap NATS Streams (AGENTS, INCIDENTS, HUMAN, BUSINESS)
python scripts/init_nats.py

# 3. Initialize Database Schema
python init_schema.py
```

### 4. Run the Agent Swarm & Inject Chaos Faults (Live Demo Step)

#### Step A: Launch the Agents
```bash
# In terminal 1: Run the Orchestrator
python -m agents.orchestrator.src.orchestrator_agent

# In terminal 2: Run the Observer
python -m agents.observer.src.main --type metrics

# In terminal 3: Run the Diagnoser
python -m agents.diagnoser.src.rca_engine
```

#### Step B: Inject a Chaos Failure
```bash
# In terminal 4: Inject CPU stress into a target container
python -c "from scripts.chaos.injector import stress_cpu; stress_cpu('user-svc', cores=2, duration_seconds=60)"
```

#### Step C: What You Will See During the Demo
1. **Detection:** The Observer detects the CPU spike anomaly and publishes `anomaly_detected` to NATS.
2. **State Transition:** The Orchestrator receives the anomaly and initializes a new Incident FSM (`detecting` ➔ `diagnosing`).
3. **LLM Diagnosis:** The Diagnoser picks up the incident, feeds the context to Google Gemini, and determines the root cause.
4. **Safety & Remediation:** The Safety Agent checks blast radius. If low risk, the Remediator executes the runbook fix; if high risk, it triggers a human approval gate.
5. **Resolution:** The Orchestrator verifies service recovery and transitions the incident state to `resolved`.

---

## 📝 Repository Commit History (8-Phase Build)

1. `Phase 1: Setup shared core settings, logging, messaging schema, and database models`
2. `Phase 2: Add base infrastructure and NATS JetStream messaging integration`
3. `Add BaseAgent and Orchestrator IncidentFSM engine`
4. `Add Observer agent anomaly detection pipeline`
5. `Add Diagnoser agent LLM root cause analysis engine`
6. `Add Remediator runbook engine and Safety blast radius calculator`
7. `Add Learner agent vector indexing pipeline`
8. `Add scripts and playground services`
