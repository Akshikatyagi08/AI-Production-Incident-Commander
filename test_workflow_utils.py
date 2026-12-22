
from agents.workflow_utils import execute_agent, execute_agent_with_retry


# ==========================================
# TEST 1: SUCCESSFUL AGENT
# ==========================================

def successful_agent():

    return "Agent completed successfully"


print("\n========== TEST 1: SUCCESSFUL AGENT ==========")

result = execute_agent("Test Agent", successful_agent)

assert result["status"] == "success"

print("Test 1 passed!")


# ==========================================
# TEST 2: FAILING AGENT
# ==========================================

def failing_agent():

    raise RuntimeError("Simulated agent failure")


print("\n========== TEST 2: FAILING AGENT ==========")

result = execute_agent("Test Agent", failing_agent)

assert result["status"] == "failed"

print("Test 2 passed!")


# ==========================================
# TEST 3: RETRY UNTIL SUCCESS
# ==========================================

attempt_counter = 0


def temporary_failing_agent():

    global attempt_counter

    attempt_counter += 1

    print(f"Agent function called {attempt_counter} time(s)")

    if attempt_counter < 3:

        raise RuntimeError("Temporary API failure")

    return "Recovered successfully!"


print("\n========== TEST 3: RETRY UNTIL SUCCESS ==========")

result = execute_agent_with_retry(
    "Retry Test Agent",
    temporary_failing_agent,
    max_attempts=3,
    retry_delay=1
)

assert result["status"] == "success"
assert result["attempts"] == 3
assert result["result"] == "Recovered successfully!"
assert attempt_counter == 3

print("Test 3 passed! Agent recovered after retries.")


# ==========================================
# FINAL RESULT
# ==========================================

print("\nALL WORKFLOW UTILITY TESTS PASSED!")

# --------------------------------------------------
# TEST: INCIDENT DECISION PATHWAY
# --------------------------------------------------

from agents.workflow_utils import determine_incident_pathway


print("\n========== TEST: INCIDENT DECISION PATHWAY ==========")

# Test 1: LOW severity
low_result = determine_incident_pathway({
    "severity": "LOW"
})

assert low_result["pathway"] == "normal"


# Test 2: MEDIUM severity
medium_result = determine_incident_pathway({
    "severity": "MEDIUM"
})

assert medium_result["pathway"] == "normal"


# Test 3: HIGH severity
high_result = determine_incident_pathway({
    "severity": "HIGH"
})

assert high_result["pathway"] == "urgent"


# Test 4: CRITICAL severity
critical_result = determine_incident_pathway({
    "severity": "CRITICAL"
})

assert critical_result["pathway"] == "urgent"


print("LOW      ->", low_result["pathway"])
print("MEDIUM   ->", medium_result["pathway"])
print("HIGH     ->", high_result["pathway"])
print("CRITICAL ->", critical_result["pathway"])

print("\nAll decision pathway tests passed!")

# --------------------------------------------------
# TEST: WORKFLOW DECISION ENGINE
# --------------------------------------------------

from agents.workflow_utils import decide_next_action

print("\n========== DECISION ENGINE TESTS ==========")


# TEST 1: Log Analyzer failed

log_failed = {
    "status": "failed"
}

decision1 = decide_next_action(log_failed)

assert decision1["next_action"] == "stop_workflow"

print("Test 1 passed: Log Analyzer failure -> Stop workflow")


# TEST 2: Log Analyzer success, RCA not executed

log_success = {
    "status": "success"
}

decision2 = decide_next_action(
    log_success,
    rca_result=None
)

assert decision2["next_action"] == "run_rca"

print("Test 2 passed: Log success -> Run RCA")


# TEST 3: RCA failed

rca_failed = {
    "status": "failed"
}

decision3 = decide_next_action(
    log_success,
    rca_failed
)

assert decision3["next_action"] == "skip_severity"

print("Test 3 passed: RCA failure -> Skip Severity")


# TEST 4: RCA success

rca_success = {
    "status": "success"
}

decision4 = decide_next_action(
    log_success,
    rca_success
)

assert decision4["next_action"] == "run_severity"

print("Test 4 passed: RCA success -> Run Severity")


print("\nAll Decision Engine tests passed!")