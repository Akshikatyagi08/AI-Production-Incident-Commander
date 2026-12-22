
import json
from pathlib import Path

from agents.incident_severity_agent import assess_severity


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parent

# Read original application logs
LOG_FILE = PROJECT_ROOT / "logs" / "payment_app.log"

with open(LOG_FILE, "r") as file:
    logs = file.read()


# Sample Log Analyzer report based on our existing incident
log_analyzer_report = {
    "incident_summary": "Multiple payment processing failures",
    "errors_found": [
        "ValueError: Database configuration is missing",
        "RuntimeError: Unexpected payment processing error",
        "ConnectionError: Database connection failed"
    ],
    "evidence": [
        "Database configuration is missing",
        "Unexpected payment processing error",
        "Database connection failed"
    ],
    "hypotheses": [
        "Missing database configuration",
        "Unexpected error in payment logic",
        "Database connectivity issue"
    ],
    "confidence": "medium",
    "missing_information": [
        "Database configuration details",
        "Database connection status"
    ],
    "debugging_steps": [
        "Verify database configuration",
        "Check database connectivity",
        "Inspect payment processing code"
    ]
}


# Sample RCA report
rca_report = {
    "confirmed_facts": [
        "Database configuration error detected",
        "Unexpected runtime error detected",
        "Database connection failure detected"
    ],
    "possible_root_causes": [
        "ValueError: Missing database configuration",
        "RuntimeError: Unexpected runtime error",
        "ConnectionError: Database connectivity issue"
    ],
    "supporting_evidence": [
        "Database configuration is missing",
        "Unexpected payment processing error",
        "Database connection failed"
    ],
    "missing_information": [
        "Database configuration details",
        "Database connection status"
    ],
    "recommended_checks": [
        "Verify database configuration",
        "Check database connectivity",
        "Inspect payment code"
    ],
    "conclusion_status": "inconclusive"
}


print("\n========== SEVERITY AGENT TEST ==========\n")

severity_report = assess_severity(
    logs,
    log_analyzer_report,
    rca_report
)

print("\nFINAL SEVERITY REPORT:\n")

print(json.dumps(severity_report, indent=4))


# Basic output validation
required_fields = [
    "severity",
    "priority",
    "impact",
    "urgency",
    "reasoning",
    "limitations"
]

for field in required_fields:
    if field not in severity_report:
        raise ValueError(f"Missing field in severity report: {field}")


# Check allowed severity
allowed_severities = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]

if severity_report["severity"] not in allowed_severities:
    raise ValueError("Invalid severity level returned by AI")


# Check allowed priority
allowed_priorities = ["P1", "P2", "P3", "P4"]

if severity_report["priority"] not in allowed_priorities:
    raise ValueError("Invalid priority returned by AI")


print("\nSeverity report validation passed!")
print("\n========== TEST COMPLETED ==========")
