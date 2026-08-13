# ⚡ SANJEEVANI: Autonomous SRE Agent Swarm

> **Self-Healing Infrastructure Powered by Multi-Agent AI** — Continuously monitors, diagnoses root causes with LLMs, and autonomously executes remediations before your users even notice.

---

## 🌊 Incident Resolution Lifecycle (Realtime Flow)

```mermaid
sequenceDiagram
    autonumber
    participant Metrics as 📊 Prometheus/Probes
    participant Observer as 👁️ Observer Agent
    participant NATS as ⚡ NATS JetStream
    participant Orch as 🔄 Orchestrator (FSM)
    participant Diagnoser as 🧠 Diagnoser (Gemini LLM)
    participant Safety as 🛡️ Safety Agent
    participant Remediator as 🛠️ Remediator Agent
    participant Learner as 📚 Learner (Vector RAG)

    Note over Metrics, Observer: Infrastructure Anomaly Occurs
    Metrics-->>Observer: CPU Spike / High Error Rate (5xx)
    Observer->>NATS: Publish: anomaly_detected
    NATS-->>Orch: Trigger Incident FSM (detecting ➔ diagnosing)
    Orch->>NATS: Request: diagnose_incident
    NATS-->>Diagnoser: Consume context & logs
    
    rect rgb(230, 240, 255)
        Note over Diagnoser: Gemini AI Causal Reasoning
        Diagnoser->>Diagnoser: Compute Root Cause & Recommended Fix
    end
    
    Diagnoser->>NATS: Publish: incident_diagnosed
    NATS-->>Safety: Evaluate Risk & Blast Radius
    
    alt Action is Low Risk
        Safety->>Remediator: Approve Action Execution
        Remediator->>Remediator: Execute Runbook (Container Restart / Rollback)
        Remediator-->>Orch: Action Complete
        Orch->>Orch: Verify Metrics & Mark Incident [RESOLVED]
    else Action is High Risk
        Safety-->>Orch: Request Human-in-the-Loop Approval
    end

    Orch->>Learner: Index Incident & Resolution for Future RAG
```

---

## 💡 System Architecture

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
                                              |
                                   +----------v----------+
                                   |   NATS JetStream    |  <-- High-Speed Event Bus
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

## 🤖 The Swarm: Agent Roles

| Agent | Icon | Core Duty |
|-------|------|-----------|
| **Observer** | 👁️ | Real-time metric polling (Prometheus) & synthetic traffic probes using dynamic z-score baselines. |
| **Diagnoser** | 🧠 | Gathers multi-modal telemetry (logs, metrics, traces) and uses Google Gemini LLM for causal root-cause analysis. |
| **Remediator** | 🛠️ | Matches diagnosis outputs to automated runbooks (restarts, scale-ups, rollbacks). |
| **Safety** | 🛡️ | Computes topological dependency graph blast-radius and guards human-in-the-loop approval gates. |
| **Orchestrator** | 🔄 | Manages state machine transitions, timeout handling, retries, and incident timeline assembly. |
| **Learner** | 📚 | Stores resolved incident post-mortems into a vector database for similarity-based RAG retrieval. |

---

## 🔄 Finite State Machine (FSM)

```
 [detecting] ──► [diagnosing] ──► [proposing_remediation] ──► [safety_review] ──► [executing] ──► [verifying] ──► [resolved]
                                                                   │
                                                            (High Risk Action)
                                                                   ▼
                                                      [pending_human_approval]
```

---

## 🎬 Local Demo Walkthrough

### 1. Setup Environment
```bash
cp .env.example .env
# Set your GEMINI_API_KEY in .env
```

### 2. Launch Infrastructure
```bash
# Start Postgres, Redis, and NATS JetStream
docker compose -f docker-compose.infrastructure.yml up -d

# Bootstrap JetStream Streams
python scripts/init_nats.py

# Initialize Database Schemas
python init_schema.py
```

### 3. Start Swarm Agents & Run Live Fault Simulation
```bash
# Terminal 1: Orchestrator
python -m agents.orchestrator.src.orchestrator_agent

# Terminal 2: Observer
python -m agents.observer.src.main --type metrics

# Terminal 3: Diagnoser
python -m agents.diagnoser.src.rca_engine

# Terminal 4: Inject Chaos Fault
python -c "from scripts.chaos.injector import stress_cpu; stress_cpu('user-svc', cores=2, duration_seconds=60)"
```
