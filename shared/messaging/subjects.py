"""
NATS JetStream subject constants.
"""

ORCHESTRATOR_COMMANDS = "agents.orchestrator.commands"
OBSERVER_ANOMALIES = "agents.observer.anomalies"
DIAGNOSER_REQUESTS = "agents.diagnoser.requests"
DIAGNOSER_RESULTS = "agents.diagnoser.results"
REMEDIATOR_PROPOSALS = "agents.remediator.proposals"
REMEDIATOR_EXECUTIONS = "agents.remediator.executions"
SAFETY_REVIEWS = "agents.safety.reviews"
SAFETY_DECISIONS = "agents.safety.decisions"
LEARNING_FEEDBACK = "agents.learning.feedback"
AGENT_HEARTBEAT = "agents.heartbeat"
INCIDENTS_LIFECYCLE = "incidents.lifecycle"
HUMAN_APPROVALS = "human.approvals"
HUMAN_APPROVALS_RESPONSES = "human.approvals.responses"

ORDERS_CREATED = "orders.created"
PAYMENTS_COMPLETED = "payments.completed"
PAYMENTS_FAILED = "payments.failed"
INVENTORY_LOW = "inventory.low"

STREAMS: dict[str, dict] = {
    "AGENTS": {
        "subjects": [
            ORCHESTRATOR_COMMANDS,
            OBSERVER_ANOMALIES,
            DIAGNOSER_REQUESTS,
            DIAGNOSER_RESULTS,
            REMEDIATOR_PROPOSALS,
            REMEDIATOR_EXECUTIONS,
            SAFETY_REVIEWS,
            SAFETY_DECISIONS,
            LEARNING_FEEDBACK,
            AGENT_HEARTBEAT,
        ],
        "max_age": 86_400,
        "max_msgs": 1_000_000,
        "storage": "file",
    },
    "INCIDENTS": {
        "subjects": [INCIDENTS_LIFECYCLE],
        "max_age": 7 * 86_400,
        "max_msgs": 100_000,
        "storage": "file",
    },
    "HUMAN": {
        "subjects": [HUMAN_APPROVALS, HUMAN_APPROVALS_RESPONSES],
        "max_age": 3_600,
        "max_msgs": 10_000,
        "storage": "memory",
    },
    "BUSINESS": {
        "subjects": [ORDERS_CREATED, PAYMENTS_COMPLETED, PAYMENTS_FAILED, INVENTORY_LOW],
        "max_age": 3 * 86_400,
        "max_msgs": 500_000,
        "storage": "file",
    },
}
