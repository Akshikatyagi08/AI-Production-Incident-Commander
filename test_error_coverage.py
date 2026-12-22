from agents.root_cause_agent import validate_rca_report
from agents.log_analyzer import read_logs, extract_tracebacks


# Read original logs
logs = read_logs()

# Errors detected by Log Analyzer
investigation_report = {
    "errors_found": [
        "ValueError: Database configuration is missing",
        "RuntimeError: Unexpected payment processing error",
        "ConnectionError: Database connection failed"
    ]
}


# ==========================================
# TEST 1: INCOMPLETE RCA (EXPECTED TO FAIL)
# ==========================================

bad_rca_report = {
    "confirmed_facts": [
        "Three errors occurred during payment processing."
    ],

    "possible_root_causes": [
        "ValueError occurred because database configuration is missing.",
        "RuntimeError occurred because of an unexpected runtime failure."
    ],

    "supporting_evidence": [
        "Payment processing failed"
    ],

    "missing_information": [
        "Exact reason for database connection failure."
    ],

    "recommended_checks": [
        "Inspect database configuration.",
        "Check database connectivity."
    ],

    "conclusion_status": "inconclusive"
}


print("\n========== TEST 1: INCOMPLETE RCA ==========\n")

try:
    validate_rca_report(
        bad_rca_report,
        logs,
        investigation_report
    )

    print("TEST FAILED ❌ Bad report was accepted!")

except ValueError as error:
    print("TEST PASSED ✅ Bad report was rejected.")
    print("Reason:", error)


# ==========================================
# TEST 2: COMPLETE RCA (EXPECTED TO PASS)
# ==========================================

good_rca_report = {
    "confirmed_facts": [
        "Three distinct payment processing errors occurred.",
        "A ValueError occurred due to missing database configuration.",
        "A RuntimeError occurred due to an unexpected payment processing error.",
        "A ConnectionError occurred due to database connection failure."
    ],

    "possible_root_causes": [
        "ValueError: Database configuration may be missing or incomplete.",
        "RuntimeError: An unexpected runtime failure occurred in payment processing.",
        "ConnectionError: Database connection could not be established."
    ],

    # Use actual traceback blocks extracted from the original logs
    "supporting_evidence": extract_tracebacks(logs),

    "missing_information": [
        "The exact trigger for the RuntimeError is unknown.",
        "The actual database connectivity status is unknown."
    ],

    "recommended_checks": [
        "Verify database configuration.",
        "Investigate the RuntimeError.",
        "Test database connectivity."
    ],

    "conclusion_status": "inconclusive"
}


print("\n========== TEST 2: COMPLETE RCA ==========\n")

try:
    validated_report = validate_rca_report(
        good_rca_report,
        logs,
        investigation_report
    )

    print("TEST PASSED ✅ Complete RCA accepted.")

except ValueError as error:
    print("TEST FAILED ❌ Complete RCA was rejected.")
    print("Reason:", error)


print("\n========== ALL TESTS FINISHED ==========")

# ==========================================
# TEST 3: UNSUPPORTED CLAIM (EXPECTED TO FAIL)
# ==========================================

# Copy the valid report so we don't modify Test 2
fake_rca_report = good_rca_report.copy()

fake_rca_report["confirmed_facts"] = (
    good_rca_report["confirmed_facts"].copy()
)

# Inject a fake fact that is NOT present in the logs
fake_rca_report["confirmed_facts"].append(
    "The database server crashed due to memory exhaustion."
)

print("\n========== TEST 3: UNSUPPORTED CLAIM ==========\n")

try:

    validate_rca_report(
        fake_rca_report,
        logs,
        investigation_report
    )

    print("TEST FAILED ❌ Unsupported claim was accepted!")

except ValueError as error:

    if "Unsupported confirmed claim detected" in str(error):

        print("TEST PASSED ✅ Unsupported claim rejected.")
        print("Reason:", error)

    else:

        print("TEST FAILED ❌ Report failed for a different reason.")
        print("Reason:", error)


print("\n========== DAY 9 TESTS FINISHED ==========")

# ==========================================
# TEST 4: UNCONFIRMED HYPOTHESIS (EXPECTED TO PASS)
# ==========================================

hypothesis_rca_report = good_rca_report.copy()

hypothesis_rca_report["possible_root_causes"] = (
    good_rca_report["possible_root_causes"].copy()
)

hypothesis_rca_report["possible_root_causes"].append(
    "The database server may have crashed due to memory exhaustion."
)

print("\n========== TEST 4: UNCONFIRMED HYPOTHESIS ==========\n")

try:

    validate_rca_report(
        hypothesis_rca_report,
        logs,
        investigation_report
    )

    print("TEST PASSED ✅ Unconfirmed hypothesis allowed.")

except ValueError as error:

    print("TEST FAILED ❌ Hypothesis was wrongly rejected.")
    print("Reason:", error)


print("\n========== FINAL DAY 9 TEST RESULTS ==========")

# ==========================================
# TEST 5: INCORRECT EVIDENCE (EXPECTED TO FAIL)
# ==========================================

wrong_evidence_report = good_rca_report.copy()

wrong_evidence_report["supporting_evidence"] = (
    good_rca_report["supporting_evidence"].copy()
)

# Intentionally remove the ValueError traceback
# so its correct evidence is missing
wrong_evidence_report["supporting_evidence"].pop(0)

print("\n========== TEST 5: INCORRECT EVIDENCE ==========\n")

try:

    validate_rca_report(
        wrong_evidence_report,
        logs,
        investigation_report
    )

    print("TEST FAILED ❌ Report with missing evidence was accepted!")

except ValueError as error:

    if "No matching evidence found for error" in str(error):

        print("TEST PASSED ✅ Missing evidence rejected.")
        print("Reason:", error)

    else:

        print("TEST FAILED ❌ Report failed for a different reason.")
        print("Reason:", error)


print("\n========== DAY 10 TEST RESULTS ==========")