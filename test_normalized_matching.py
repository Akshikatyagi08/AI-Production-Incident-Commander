
import os
import agents.incident_memory as memory_module


# Use separate test memory
memory_module.MEMORY_FILE = "memory/test_normalized_matching.json"

if os.path.exists(memory_module.MEMORY_FILE):
    os.remove(memory_module.MEMORY_FILE)


# Historical incident with different formatting
past_incident = {
    "incident_id": "NORM-001",
    "incident_summary": "Database connection incident",
    "severity": "HIGH",
    "root_cause": ["Database service unavailable"],
    "recommended_checks": ["Check database connectivity"],
    "errors_found": ["database connection failed"]
}

memory_module.save_incident_to_memory(past_incident)


# Current error uses uppercase and punctuation
current_errors = [
    "DATABASE-Connection: FAILED!!!"
]


# Search memory
similar_incidents = memory_module.find_similar_incidents(
    current_errors
)


# Validate match
print("\n========== NORMALIZED MATCHING TEST ==========")

assert len(similar_incidents) == 1

match = similar_incidents[0]

assert match["incident"]["incident_id"] == "NORM-001"

print("Current error:", current_errors[0])
print("Historical error:", past_incident["errors_found"][0])
print("Matched errors:", match["matched_errors"])

print("\nTEST PASSED: Normalized matching works!")


# Cleanup
os.remove(memory_module.MEMORY_FILE)

print("Test memory cleaned up!")
