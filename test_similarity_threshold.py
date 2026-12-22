
import os
import agents.incident_memory as memory_module


# Separate test memory
memory_module.MEMORY_FILE = "memory/test_similarity_threshold.json"

if os.path.exists(memory_module.MEMORY_FILE):
    os.remove(memory_module.MEMORY_FILE)


# --------------------------------------------------
# CREATE HISTORICAL INCIDENTS
# --------------------------------------------------

test_incidents = [
    {
        "incident_id": "THRESH-001",
        "incident_summary": "Database connection timeout",
        "severity": "HIGH",
        "root_cause": ["Database connection issue"],
        "recommended_checks": ["Check database connectivity"],
        "errors_found": ["database connection timeout"]
    },
    {
        "incident_id": "THRESH-002",
        "incident_summary": "Database issue with low similarity",
        "severity": "MEDIUM",
        "root_cause": ["Database failure"],
        "recommended_checks": ["Check database logs"],
        "errors_found": ["database timeout"]
    },
    {
        "incident_id": "THRESH-003",
        "incident_summary": "Frontend issue",
        "severity": "LOW",
        "root_cause": ["CSS issue"],
        "recommended_checks": ["Inspect CSS"],
        "errors_found": ["frontend css broken"]
    }
]


# Save test incidents
for incident in test_incidents:
    memory_module.save_incident_to_memory(incident)


# --------------------------------------------------
# CURRENT ERROR
# --------------------------------------------------

current_errors = ["database connection failed"]


# --------------------------------------------------
# SEARCH HISTORICAL MEMORY
# --------------------------------------------------

similar_incidents = memory_module.find_similar_incidents(
    current_errors
)


matched_ids = [
    match["incident"]["incident_id"]
    for match in similar_incidents
]


print("\n========== THRESHOLD VALIDATION ==========")
print("Matched incident IDs:", matched_ids)


# --------------------------------------------------
# VALIDATION
# --------------------------------------------------

# Similarity = 2/4 = 0.50
assert "THRESH-001" in matched_ids

# Similarity = 1/4 = 0.25
assert "THRESH-002" not in matched_ids

# Unrelated error
assert "THRESH-003" not in matched_ids


print("\nTEST PASSED: Similarity threshold enforced correctly!")


# Cleanup
os.remove(memory_module.MEMORY_FILE)

print("Test memory cleaned up!")
