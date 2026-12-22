
import json
from groq import Groq
from dotenv import load_dotenv

from agents.severity_validator import validate_severity_report

load_dotenv()

client = Groq()

print("Groq API key loaded successfully!")


def assess_severity(logs, log_analyzer_report, rca_report):

    print("\nStarting Incident Severity Agent...")

    # Keep previous agent reports compact
    compact_log_report = {
        "incident_summary": log_analyzer_report.get("incident_summary", ""),
        "errors_found": log_analyzer_report.get("errors_found", [])
    }

    compact_rca_report = {
        "possible_root_causes": rca_report.get("possible_root_causes", []),
        "conclusion_status": rca_report.get("conclusion_status", "inconclusive")
    }

    prompt = f"""
You are a production incident severity assessment agent.

Assess this incident using the evidence below.

LOGS:
{logs}

LOG ANALYZER:
{json.dumps(compact_log_report)}

RCA:
{json.dumps(compact_rca_report)}

Severity must be LOW, MEDIUM, HIGH, or CRITICAL.
Priority must be P1, P2, P3, or P4.

Rules:
- Use evidence only.
- Do not assume a complete outage.
- Multiple errors do not automatically mean CRITICAL.
- Do not invent user counts or financial losses.
- Keep every explanation short.
- Limit limitations to 3 items.

Return ONLY this JSON with short values:
{{
  "severity": "MEDIUM",
  "priority": "P2",
  "impact": "Short description",
  "urgency": "Short description",
  "reasoning": "Short evidence-based explanation",
  "limitations": ["Unknown information"]
}}
"""

    # First AI attempt
    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.1,
            max_tokens=1600,
            response_format={"type": "json_object"}
        )

        raw_response = response.choices[0].message.content

        print("\nRAW SEVERITY RESPONSE:")
        print(repr(raw_response))

        severity_report = json.loads(raw_response)

    except Exception as first_error:

        print("\nFirst severity attempt failed.")
        print("Retrying with a simpler prompt...")

        retry_prompt = f"""
Classify this production incident.

Errors:
{json.dumps(compact_log_report["errors_found"])}

Root cause possibilities:
{json.dumps(compact_rca_report["possible_root_causes"])}

Do not assume the whole service is down.
Do not invent user counts or financial loss.

Return short valid JSON only with these keys:
severity, priority, impact, urgency, reasoning, limitations

Severity: LOW/MEDIUM/HIGH/CRITICAL
Priority: P1/P2/P3/P4
Limitations must be a list of strings.
"""

        retry_response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "user",
                    "content": retry_prompt
                }
            ],
            temperature=0.1,
            max_tokens=1600,
            response_format={"type": "json_object"}
        )

        retry_raw = retry_response.choices[0].message.content

        print("\nRETRY SEVERITY RESPONSE:")
        print(repr(retry_raw))

        severity_report = json.loads(retry_raw)

    print("\nSeverity assessment generated successfully!")

    # Validate the generated report
    print("\n========== SEVERITY VALIDATION ==========")

    validate_severity_report(severity_report)

    print("Severity report accepted!")

    return severity_report
