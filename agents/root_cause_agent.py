import json

from agents.log_analyzer import (
    read_logs,
    investigate_logs,
    client,
    extract_tracebacks
)


def normalize_text(text):
    """Normalize escaped log text for consistent comparisons."""
    text = text.replace("\\\\n", "\n")
    text = text.replace("\\n", "\n")
    text = text.replace("\\\\", "\\")
    text = text.replace('\\"', '"')
    return " ".join(text.split()).lower()



# --------------------------------------------------
# STEP 1: RCA REPORT VALIDATION
# --------------------------------------------------

def validate_rca_report(rca_report, original_logs, investigation_report):

    required_fields = [
        "confirmed_facts",
        "possible_root_causes",
        "supporting_evidence",
        "missing_information",
        "recommended_checks",
        "conclusion_status"
    ]

    # Check that all required fields exist.
    for field in required_fields:
        if field not in rca_report:
            raise ValueError(f"Missing required field: {field}")

    # Check that list fields are lists containing only strings.
    list_fields = [
        "confirmed_facts",
        "possible_root_causes",
        "supporting_evidence",
        "missing_information",
        "recommended_checks"
    ]
    for field in list_fields:
        if not isinstance(rca_report[field], list):
            raise ValueError(f"{field} must be a list.")

        for item in rca_report[field]:
            if not isinstance(item, str):
                raise ValueError(f"Every item in {field} must be a string.")

    # Check conclusion status.
    allowed_statuses = ["confirmed", "inconclusive"]
    if rca_report["conclusion_status"] not in allowed_statuses:
        raise ValueError("Invalid conclusion_status.")

      # --------------------------------------------------
    # CHECK 1: ERROR COVERAGE VALIDATION
    # --------------------------------------------------

    detected_errors = investigation_report.get("errors_found", [])

    if not detected_errors:
        raise ValueError("Log Analyzer did not detect any errors.")

    all_root_causes = " ".join(rca_report["possible_root_causes"]).lower()

    for error in detected_errors:
        error_type = error.split(":", 1)[0].strip().lower()

        if error_type not in all_root_causes:
            raise ValueError(
                f"RCA did not cover detected error type '{error_type}' for error: {error}"
            )

    print("Error coverage validation successful!")

     # --------------------------------------------------
    # CHECK 2: EVIDENCE-TO-ERROR MATCHING
    # --------------------------------------------------

    supporting_evidence = rca_report["supporting_evidence"]



    for error in detected_errors:
        error_parts = error.split(":", 1)


        if len(error_parts) == 2:
            error_type = error_parts[0].strip().lower()
            error_message = error_parts[1].strip().lower()
        else:
            error_type = None
            error_message = error.strip().lower()


        matched = False


        for evidence in supporting_evidence:
            evidence_text = normalize_text(evidence)

            if error_message in evidence_text:
                if error_type is None or error_type in evidence_text:
                    matched = True
                    break


        if not matched:
            raise ValueError(
                f"No matching evidence found for error: {error}"
            )

    print("Evidence-to-error matching validation successful!")

    # --------------------------------------------------
    # CHECK 3: UNSUPPORTED CLAIM VALIDATION
    # --------------------------------------------------

    suspicious_claims = [
        "server crashed",
        "database crashed",
        "out of memory",
        "memory exhaustion",
        "server downtime",
        "network outage",
        "disk failure",
        "hardware failure"
    ]

    normalized_logs_for_claims = original_logs.lower()



    for fact in rca_report["confirmed_facts"]:
        normalized_fact = fact.lower()


        for claim in suspicious_claims:
            if claim in normalized_fact:
                if claim not in normalized_logs_for_claims:
                    raise ValueError(
                        f"Unsupported confirmed claim detected: {claim}"
                    )

    print("Unsupported claim validation successful!")


    # Supporting evidence must not be empty.
    if not supporting_evidence:
        raise ValueError("No supporting evidence found.")


    # --------------------------------------------------
    # CHECK 4: EVIDENCE MUST EXIST IN ORIGINAL LOGS
    # --------------------------------------------------

    normalized_logs = normalize_text(original_logs)



    for item in supporting_evidence:
        normalized_item = normalize_text(item)


        if normalized_item not in normalized_logs:
            raise ValueError(
                f"Evidence not found in original logs: {item}"
            )

    print("Evidence existence validation successful!")

     # --------------------------------------------------
    # CHECK 5: TRACEBACK EXTRACTION + EVIDENCE COMPLETENESS
    # --------------------------------------------------

    traceback_blocks = extract_tracebacks(original_logs)

    print("\n========== RCA VALIDATOR DEBUG ==========")
    print("Tracebacks extracted:", len(traceback_blocks))



    for traceback in traceback_blocks:
        exception_line = traceback.strip().splitlines()[-1]
        print("Expected exception:", exception_line)



    for traceback in traceback_blocks:
        exception_line = traceback.strip().splitlines()[-1]
        normalized_exception = normalize_text(exception_line)

        exception_found = False


        for evidence in supporting_evidence:
            normalized_evidence = normalize_text(evidence)


            if normalized_exception in normalized_evidence:
                exception_found = True
                break


        if not exception_found:
            raise ValueError(
                f"RCA missing evidence for exception: {exception_line}"
            )

    print("Evidence completeness check passed!")
    print("\nRCA validation successful!")

    return rca_report

# --------------------------------------------------
# STEP 2: ROOT CAUSE ANALYSIS AGENT
# --------------------------------------------------

def analyze_root_cause(logs, investigation_report , similar_incidents=None):

    print("\nStarting Root Cause Analysis Agent...")

    # Convert Log Analyzer report into JSON text.
    report_data = json.dumps(investigation_report, indent=4)


    # Convert historical knowledge into readable context

    memory_context = ""

    if similar_incidents:

        memory_context = "\n\nPREVIOUS INCIDENT KNOWLEDGE:\n"

        for incident in similar_incidents:

            memory_context += f"""
Incident ID: {incident.get('incident_id')}
Summary: {incident.get('incident_summary')}
Severity: {incident.get('severity')}
Root Cause: {incident.get('root_cause')}
Recommended Checks: {incident.get('recommended_checks')}
Matched Errors: {incident.get('matched_errors')}
Match Count: {incident.get('match_count')}
"""


    else:

        memory_context = "\n\nNo similar past incidents were found.\n"



     # Prompt for RCA Agent.
    prompt = f"""
You are a Root Cause Analysis Agent.\n
Your job is to investigate software incidents using the original application logs
and the report provided by the Log Analyzer Agent.

ORIGINAL APPLICATION LOGS:
{logs}

LOG ANALYZER REPORT:
{report_data}

PREVIOUS INCIDENT MEMORY:
{memory_context}

Analyze the incident carefully.
HISTORICAL KNOWLEDGE RULES:

1. Use previous incidents only as reference, not as proof.
2. A previous root cause must never automatically become
   the current incident's root cause.
3. Compare historical errors with the current application logs.
4. Use previous recommended checks as suggestions for
   further investigation when relevant.
5. If historical knowledge does not match current evidence,
   ignore it.
6. Clearly separate current log evidence from historical
   information.
7. Never claim that a previous fix was successful unless
   the available data explicitly confirms it.

IMPORTANT RULES:
1. Separate confirmed facts from possible root causes.
2. Never present a hypothesis as a confirmed fact.
3. A database connection error does not automatically prove that the database server is down.
4. Use only information supported by the provided logs.
5. If the exact root cause cannot be established, use "inconclusive".

EVIDENCE COVERAGE RULES:
1. Analyze every distinct error found in the logs.
2. Include supporting evidence for every distinct error.
3. Do not skip any error, even if it appears unrelated.
4. Associate evidence with the correct exception.
5. Include the exception type and message.
6. Include traceback location when available.
7. Do not treat different errors as one root cause without sufficient evidence.
8. If the root cause is uncertain, remain inconclusive.

The logs contain different error types. Do not assume they all have the same root cause.

Return ONLY valid JSON. Use exactly this structure:
{{
    "confirmed_facts": [],
    "possible_root_causes": [],
    "supporting_evidence": [],
    "missing_information": [],
    "recommended_checks": [],
    "conclusion_status": "inconclusive"
}}

IMPORTANT RULES FOR supporting_evidence:
- supporting_evidence must be a list of strings.
- Do NOT return dictionaries or objects inside supporting_evidence.
- Each string must contain actual evidence copied from the original logs.
- Include the relevant exception message and traceback details.
- Do not invent evidence.
- Include enough actual log text so the validator can verify evidence.

IMPORTANT OUTPUT RULES:
- Keep confirmed_facts concise.
- Keep possible_root_causes concise and directly related to the errors.
- Do not repeat the same evidence in other fields.
- Keep missing_information to a maximum of 3 items.
- Keep recommended_checks to a maximum of 3 items.
- Do not add unnecessary explanations.
- Return complete valid JSON.
- Never sacrifice evidence accuracy just to shorten the response.


CRITICAL ERROR-COVERAGE REQUIREMENT:
For EVERY error in the Log Analyzer report, include its exact exception type
(e.g., ValueError, RuntimeError, ConnectionError) explicitly in at least one
possible_root_causes item.
Start the relevant possible_root_causes item with the exact exception type followed
by a colon, for example:
"ValueError: Missing database configuration ..."
"RuntimeError: Unexpected internal payment processing error ..."
"ConnectionError: Database connection failure ..."
Do not omit, rename, or paraphrase the exception type itself.
"""

     # --------------------------------------------------
    # STEP 3: CALL GROQ
    # --------------------------------------------------

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.2,
            max_tokens=4500
        )

        raw_response = response.choices[0].message.content

        print("\nRAW RCA RESPONSE:")
        print(repr(raw_response))

        # Convert JSON text into Python dictionary.
        rca_report = json.loads(raw_response)

    except json.JSONDecodeError as error:
        print("RCA returned invalid JSON.")
        raise ValueError("Could not parse RCA response as JSON.") from error


    except Exception as error:
        print("RCA Agent failed:", error)
        raise

     # --------------------------------------------------
    # STEP 4: VALIDATE RCA REPORT
    # --------------------------------------------------

    validated_report = validate_rca_report(
        rca_report,
        logs,
        investigation_report
    )

    return validated_report

# --------------------------------------------------
# STEP 5: STANDALONE TEST
# --------------------------------------------------

if __name__ == "__main__":

    print("\n========== ROOT CAUSE ANALYSIS AGENT ==========\n")

    logs = read_logs()
    investigation_report = investigate_logs(logs)

    rca_report = analyze_root_cause(
        logs,
        investigation_report
    )

    print("\nFINAL RCA REPORT:\n")
    print(json.dumps(rca_report, indent=4))
