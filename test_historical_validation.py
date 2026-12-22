
import os
import agents.incident_memory as memory_module


# --------------------------------------------------
# TEST MEMORY SETUP
# --------------------------------------------------

memory_module.MEMORY_FILE = "memory/test_historical_validation.json"

if os.path.exists(memory_module.MEMORY_FILE):
    os.remove(memory_module.MEMORY_FILE)


# --------------------------------------------------
# TEST INCIDENTS
# --------------------------------------------------

test_incidents = [
    {
        "incident_id": "HIST-101",
        "incident_summary": "Database connection outage",
        "severity": "HIGH",
        "root_cause": ["Database service unreachable"],
        "recommended_checks": ["Check database connectivity"],
        "errors_found": ["Database connection failed"]
    },
    {
        "incident_id": "HIST-102",
        "incident_summary": "Database configuration missing",
        "severity": "MEDIUM",
        "root_cause": ["Missing database environment variables"],
        "recommended_checks": ["Verify database environment variables"],
        "errors_found": ["Database configuration missing"]
    },
    {
        "incident_id": "HIST-103",
        "incident_summary": "Frontend styling issue",
        "severity": "LOW",
        "root_cause": ["Incorrect CSS configuration"],
        "recommended_checks": ["Inspect frontend styles"],
        "errors_found": ["CSS layout broken"]
    }
]


# --------------------------------------------------
# SAVE TEST INCIDENTS
# --------------------------------------------------

for incident in test_incidents:
    memory_module.save_incident_to_memory(incident)


# --------------------------------------------------
# TEST 1: RELEVANT INCIDENT RETRIEVAL
# --------------------------------------------------

current_errors = [
    "Database connection failed",
    "Database configuration missing"
]

similar_incidents = memory_module.find_similar_incidents(
    current_errors
)

matched_ids = [
    match["incident"]["incident_id"]
    for match in similar_incidents
]

print("\n========== INCIDENT RELEVANCE TEST ==========")
print("Matched incident IDs:", matched_ids)

assert "HIST-101" in matched_ids
assert "HIST-102" in matched_ids
assert "HIST-103" not in matched_ids

print("TEST PASSED: Relevant incidents retrieved!")


# --------------------------------------------------
# TEST 2: HISTORICAL KNOWLEDGE EXTRACTION
# --------------------------------------------------

historical_knowledge = (
    memory_module.extract_historical_knowledge(
        similar_incidents
    )
)

print("\n========== KNOWLEDGE EXTRACTION TEST ==========")

for knowledge in historical_knowledge:
    print("\nIncident:", knowledge["incident_id"])
    print("Root Cause:", knowledge["root_cause"])
    print("Recommended Checks:", knowledge["recommended_checks"])


# --------------------------------------------------
# TEST 3: VALIDATE EXTRACTED DATA
# --------------------------------------------------

knowledge_by_id = {
    item["incident_id"]: item
    for item in historical_knowledge
}

# HIST-101 validation
assert knowledge_by_id["HIST-101"]["root_cause"] == [
    "Database service unreachable"
]

assert knowledge_by_id["HIST-101"]["recommended_checks"] == [
    "Check database connectivity"
]

# HIST-102 validation
assert knowledge_by_id["HIST-102"]["root_cause"] == [
    "Missing database environment variables"
]

assert knowledge_by_id["HIST-102"]["recommended_checks"] == [
    "Verify database environment variables"
]

# Irrelevant incident must not appear
assert "HIST-103" not in knowledge_by_id

print("\nTEST PASSED: Historical knowledge validated correctly!")


# --------------------------------------------------
# CLEANUP
# --------------------------------------------------

os.remove(memory_module.MEMORY_FILE)

print("Test memory cleaned up successfully!")
