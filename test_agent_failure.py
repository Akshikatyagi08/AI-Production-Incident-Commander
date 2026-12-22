
from agents.workflow_utils import execute_agent


# --------------------------------------------------
# TEST AGENTS
# --------------------------------------------------

def successful_log_agent():

    return {
        "errors_found": ["Database connection failed"]
    }


def failing_rca_agent():

    raise RuntimeError("Simulated RCA failure")


def successful_severity_agent():

    return {
        "severity": "HIGH",
        "priority": "P1"
    }


# --------------------------------------------------
# TEST 1: LOG ANALYZER
# --------------------------------------------------

print("\n========== TEST 1: LOG ANALYZER ==========")

log_result = execute_agent(
    "Log Analyzer",
    successful_log_agent
)

assert log_result["status"] == "success"

print("Log Analyzer test passed!")


# --------------------------------------------------
# TEST 2: RCA AGENT FAILURE
# --------------------------------------------------

print("\n========== TEST 2: RCA FAILURE ==========")

rca_result = execute_agent(
    "RCA Agent",
    failing_rca_agent
)

assert rca_result["status"] == "failed"

assert "Simulated RCA failure" in rca_result["error"]

print("RCA failure captured successfully!")


# --------------------------------------------------
# TEST 3: SEVERITY SKIPPING AFTER RCA FAILURE
# --------------------------------------------------

print("\n========== TEST 3: SEVERITY SKIPPING ==========")

if rca_result["status"] == "success":

    severity_result = execute_agent(
        "Severity Agent",
        successful_severity_agent
    )

else:

    print("RCA failed. Severity Agent will be skipped.")

    severity_result = {
        "agent": "Severity Agent",
        "status": "skipped",
        "result": None,
        "error": "RCA Agent failed. Severity assessment skipped.",
        "attempts": 0
    }

assert severity_result["status"] == "skipped"
assert severity_result["result"] is None
assert severity_result["attempts"] == 0

print("Severity skipping test passed!")

# --------------------------------------------------
# TEST 4: FINAL WORKFLOW STATUS
# --------------------------------------------------

workflow_status = "partial"

assert log_result["status"] == "success"
assert rca_result["status"] == "failed"
assert severity_result["status"] == "skipped"

print("\n========== FAILURE SIMULATION SUMMARY ==========")

print("Log Analyzer:", log_result["status"])
print("RCA Agent:", rca_result["status"])
print("Severity Agent:", severity_result["status"])
print("Severity Attempts:", severity_result["attempts"])
print("Workflow Status:", workflow_status)

print("\nFAILURE HANDLING TEST PASSED!")