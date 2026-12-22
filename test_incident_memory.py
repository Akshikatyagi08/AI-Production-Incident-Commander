# import os

# import agents.incident_memory as memory_module

# from agents.incident_memory import (
#     save_incident_to_memory,
#     find_similar_incidents
# )


# TEST_MEMORY_FILE = "memory/test_incident_memory.json"


# def test_find_similar_incidents():

#     # Use separate test memory
#     memory_module.MEMORY_FILE = TEST_MEMORY_FILE

#     # Remove old test memory
#     if os.path.exists(TEST_MEMORY_FILE):
#         os.remove(TEST_MEMORY_FILE)

#     # Past incident 1
#     incident_1 = {
#         "incident_id": "TEST-001",
#         "incident_summary": "Database connection issue",
#         "severity": "HIGH",
#         "root_cause": ["Database server unavailable"],
#         "errors_found": ["Database connection failed"]
#     }

#     # Past incident 2
#     incident_2 = {
#         "incident_id": "TEST-002",
#         "incident_summary": "Database configuration issue",
#         "severity": "MEDIUM",
#         "root_cause": ["Missing database configuration"],
#         "errors_found": ["Database server unavailable"]
#     }

#     # Past incident 3 - unrelated
#     incident_3 = {
#         "incident_id": "TEST-003",
#         "incident_summary": "Frontend styling issue",
#         "severity": "LOW",
#         "root_cause": ["CSS styling problem"],
#         "errors_found": ["Frontend CSS issue"]
#     }

#     # Save past incidents
#     save_incident_to_memory(incident_1)
#     save_incident_to_memory(incident_2)
#     save_incident_to_memory(incident_3)

#     # Current incident errors
#     current_errors = [
#         "Database connection failed",
#         "Database server unavailable"
#     ]

#     # Find similar incidents
#     results = find_similar_incidents(current_errors)

#     # Verify matching incidents found
#     assert len(results) == 2

#     matched_ids = [
#         result["incident"]["incident_id"]
#         for result in results
#     ]

#     assert "TEST-001" in matched_ids
#     assert "TEST-002" in matched_ids

#     # Verify unrelated incident was ignored
#     assert "TEST-003" not in matched_ids

#     print("\nMatched Incident IDs:", matched_ids)

#     print("\nTEST PASSED: Similar incidents retrieved correctly!")

#     # Cleanup
#     os.remove(TEST_MEMORY_FILE)


# if __name__ == "__main__":
#     test_find_similar_incidents()



import os
import agents.incident_memory as memory_module

# Use separate test memory file
memory_module.MEMORY_FILE = "memory/test_ranking.json"

# Clean old test file
if os.path.exists(memory_module.MEMORY_FILE):
    os.remove(memory_module.MEMORY_FILE)


# --------------------------------------------------
# TEST INCIDENTS
# --------------------------------------------------

test_incidents = [
    {
        "incident_id": "TEST-001",
        "errors_found": [
            "Database connection failed",
            "Payment timeout"
        ]
    },
    {
        "incident_id": "TEST-002",
        "errors_found": [
            "Database connection failed",
            "Payment timeout",
            "Database configuration missing"
        ]
    },
    {
        "incident_id": "TEST-003",
        "errors_found": [
            "Database connection failed"
        ]
    },
    {
        "incident_id": "TEST-004",
        "errors_found": [
            "Payment timeout"
        ]
    },
    {
        "incident_id": "TEST-005",
        "errors_found": [
            "Database connection failed"
        ]
    }
]


# --------------------------------------------------
# SAVE TEST INCIDENTS
# --------------------------------------------------

for incident in test_incidents:
    memory_module.save_incident_to_memory(incident)


# --------------------------------------------------
# SEARCH SIMILAR INCIDENTS
# --------------------------------------------------

current_errors = [
    "Database connection failed",
    "Payment timeout",
    "Database configuration missing"
]

results = memory_module.find_similar_incidents(
    current_errors
)


# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

print("\n========== TOP 3 RANKING TEST ==========")

for result in results:
    print(
        result["incident"]["incident_id"],
        "Match Count:",
        result["match_count"]
    )


# --------------------------------------------------
# VALIDATION
# --------------------------------------------------

# Only 3 incidents should be returned
assert len(results) == 3, (
    f"Expected 3 incidents, but got {len(results)}"
)

# Highest match count must be first
assert results[0]["incident"]["incident_id"] == "TEST-002"
assert results[0]["match_count"] == 3

# Second highest must be TEST-001
assert results[1]["incident"]["incident_id"] == "TEST-001"
assert results[1]["match_count"] == 2

# TEST-004 and TEST-005 should not be in top 3
returned_ids = [
    result["incident"]["incident_id"]
    for result in results
]

assert "TEST-004" not in returned_ids
assert "TEST-005" not in returned_ids


print("\nTEST PASSED: Top 3 incidents selected correctly!")


# --------------------------------------------------
# CLEANUP
# --------------------------------------------------

os.remove(memory_module.MEMORY_FILE)

print("Test memory file cleaned up successfully.")
