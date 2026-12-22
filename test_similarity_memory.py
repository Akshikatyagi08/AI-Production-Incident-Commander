
import os
import agents.incident_memory as memory_module


# Separate test memory
memory_module.MEMORY_FILE = "memory/test_similarity_memory.json"

if os.path.exists(memory_module.MEMORY_FILE):
    os.remove(memory_module.MEMORY_FILE)


# --------------------------------------------------
# CREATE HISTORICAL INCIDENTS
# --------------------------------------------------

test_incidents = [
    {
        "incident_id": "SIM-001",
        "incident_summary": "Database connection incident",
        "severity": "HIGH",
        "root_cause": ["Database connection failure"],
        "recommended_checks": ["Check database connectivity"],
        "errors_found": ["connection database failed"]
    },
    {
        "incident_id": "SIM-002",
        "incident_summary": "Database timeout incident",
        "severity": "MEDIUM",
        "root_cause": ["Database request timeout"],
        "recommended_checks": ["Check database response time"],
        "errors_found": ["database connection timeout"]
    },
    {
        "incident_id": "SIM-003",
        "incident_summary": "Frontend styling incident",
        "severity": "LOW",
        "root_cause": ["CSS layout problem"],
        "recommended_checks": ["Inspect frontend styles"],
        "errors_found": ["frontend css broken"]
    }
]


# Save incidents
for incident in test_incidents:
    memory_module.save_incident_to_memory(incident)


# --------------------------------------------------
# CURRENT INCIDENT
# --------------------------------------------------

current_errors = [
    "database connection failed"
]


# --------------------------------------------------
# SEARCH SIMILAR INCIDENTS
# --------------------------------------------------

similar_incidents = memory_module.find_similar_incidents(
    current_errors
)


# --------------------------------------------------
# VALIDATION
# --------------------------------------------------

matched_ids = [
    match["incident"]["incident_id"]
    for match in similar_incidents
]

print("\n========== SIMILARITY MEMORY TEST ==========")
print("Matched IDs:", matched_ids)

assert "SIM-001" in matched_ids
assert "SIM-002" in matched_ids
assert "SIM-003" not in matched_ids

print("\nTEST PASSED: Similarity-based memory search works!")


# Cleanup
os.remove(memory_module.MEMORY_FILE)

print("Test memory cleaned up!")
