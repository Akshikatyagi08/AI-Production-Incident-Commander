
import os
import agents.incident_memory as memory_module

# Use separate test memory
memory_module.MEMORY_FILE = "memory/test_historical.json"

if os.path.exists(memory_module.MEMORY_FILE):
    os.remove(memory_module.MEMORY_FILE)


# --------------------------------------------------
# TEST INCIDENT DATA
# --------------------------------------------------

test_incidents = [
    {
        "incident_id": "HIST-001",
        "incident_summary": "Database connection failure",
        "severity": "HIGH",
        "root_cause": ["Database connection timeout"],
        "recommended_checks": ["Check database connectivity"],
        "errors_found": ["Database connection failed"]
    },
    {
        "incident_id": "HIST-002",
        "incident_summary": "Payment configuration error",
        "severity": "MEDIUM",
        "root_cause": ["Missing database configuration"],
        "recommended_checks": ["Verify environment variables"],
        "errors_found": [
            "Database configuration missing",
            "Payment timeout"
        ]
    },
    {
        "incident_id": "HIST-003",
        "incident_summary": "Payment processing timeout",
        "severity": "LOW",
        "root_cause": ["Payment gateway delay"],
        "recommended_checks": ["Check payment gateway response"],
        "errors_found": ["Payment timeout"]
    }
]


# --------------------------------------------------
# SAVE TEST INCIDENTS
# --------------------------------------------------

for incident in test_incidents:
    memory_module.save_incident_to_memory(incident)


# --------------------------------------------------
# FIND SIMILAR INCIDENTS
# --------------------------------------------------

current_errors = [
    "Database connection failed",
    "Database configuration missing",
    "Payment timeout"
]

similar_incidents = memory_module.find_similar_incidents(
    current_errors
)


# --------------------------------------------------
# EXTRACT HISTORICAL KNOWLEDGE
# --------------------------------------------------

historical_knowledge = (
    memory_module.extract_historical_knowledge(
        similar_incidents
    )
)


# --------------------------------------------------
# DISPLAY EXTRACTED KNOWLEDGE
# --------------------------------------------------

print("\n========== HISTORICAL KNOWLEDGE TEST ==========")

for knowledge in historical_knowledge:

    print("\nIncident ID:", knowledge["incident_id"])
    print("Summary:", knowledge["incident_summary"])
    print("Severity:", knowledge["severity"])
    print("Root Cause:", knowledge["root_cause"])
    print("Recommended Checks:", knowledge["recommended_checks"])
    print("Matched Errors:", knowledge["matched_errors"])
    print("Match Count:", knowledge["match_count"])


# --------------------------------------------------
# VALIDATION
# --------------------------------------------------

assert len(historical_knowledge) > 0

for knowledge in historical_knowledge:

    assert "incident_id" in knowledge
    assert "incident_summary" in knowledge
    assert "severity" in knowledge
    assert "root_cause" in knowledge
    assert "recommended_checks" in knowledge
    assert "matched_errors" in knowledge
    assert "match_count" in knowledge

print("\nTEST PASSED: Historical knowledge extracted correctly!")


# --------------------------------------------------
# CLEANUP
# --------------------------------------------------

os.remove(memory_module.MEMORY_FILE)

print("Test memory cleaned up successfully.")
