
from agents.severity_validator import validate_severity_report


valid_report = {
    "severity": "MEDIUM",
    "priority": "P2",
    "impact": "Multiple payment processing failures",
    "urgency": "Immediate investigation required",
    "reasoning": "Multiple errors are present but complete service outage is not confirmed",
    "limitations": ["Affected user count is unknown"]
}


print("\n========== TEST 1: VALID REPORT ==========")

try:
    result = validate_severity_report(valid_report)
    print("TEST PASSED")
except ValueError as e:
    print("TEST FAILED:", e)


print("\n========== TEST 2: INVALID SEVERITY ==========")

bad_severity = valid_report.copy()
bad_severity["severity"] = "EXTREME"

try:
    validate_severity_report(bad_severity)
    print("TEST FAILED: Invalid severity was accepted")
except ValueError as e:
    print("TEST PASSED:", e)


print("\n========== TEST 3: INVALID PRIORITY ==========")

bad_priority = valid_report.copy()
bad_priority["priority"] = "P7"

try:
    validate_severity_report(bad_priority)
    print("TEST FAILED: Invalid priority was accepted")
except ValueError as e:
    print("TEST PASSED:", e)


print("\n========== TEST 4: MISSING FIELD ==========")

missing_field = valid_report.copy()
del missing_field["reasoning"]

try:
    validate_severity_report(missing_field)
    print("TEST FAILED: Missing field was accepted")
except ValueError as e:
    print("TEST PASSED:", e)


print("\n========== TEST 5: INVALID LIMITATIONS ==========")

bad_limitations = valid_report.copy()
bad_limitations["limitations"] = "User count unknown"

try:
    validate_severity_report(bad_limitations)
    print("TEST FAILED: Invalid limitations were accepted")
except ValueError as e:
    print("TEST PASSED:", e)


print("\n========== ALL TESTS COMPLETED ==========")
