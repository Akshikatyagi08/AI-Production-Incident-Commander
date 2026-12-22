import json
import re
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq


# --------------------------------------------------
# STEP 1: LOAD API KEY AND CREATE GROQ CLIENT
# --------------------------------------------------

load_dotenv()
client = Groq()
print("Groq API key loaded successfully!")


# --------------------------------------------------
# STEP 2: READ APPLICATION LOGS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOG_FILE = PROJECT_ROOT / "logs" / "payment_app.log"


def read_logs():
    """Read the simulator log file from the project logs folder."""
    if not LOG_FILE.exists():
        raise FileNotFoundError(
            f"Log file not found: {LOG_FILE}\n"
            "Run the payment simulator first so it creates the log file."
        )

    return LOG_FILE.read_text(encoding="utf-8", errors="replace")



# --------------------------------------------------
# STEP 3: EXTRACT TRACEBACKS LOCALLY (NO LLM REQUIRED)
# --------------------------------------------------

def extract_tracebacks(logs):
    """Extract traceback blocks from logs, ending at the exception line."""
    traceback_blocks = []
    current_block = []

    for line in logs.splitlines():
        if "Traceback (most recent call last):" in line:
            if current_block:
                traceback_blocks.append("\n".join(current_block))
            current_block = [line]
            continue

        if current_block:
            current_block.append(line)

            # Exception lines usually start with an exception class name.
            if re.match(r"^[A-Za-z_][A-Za-z0-9_.]*(Error|Exception|Interrupt|Exit)?\s*:", line.strip()):
                traceback_blocks.append("\n".join(current_block))
                current_block = []

    if current_block:
        traceback_blocks.append("\n".join(current_block))

    return traceback_blocks

# --------------------------------------------------
# STEP 4: ROBUST JSON PARSER
# --------------------------------------------------

def parse_json_response(raw_response):
    """Parse JSON even if the model adds code fences or surrounding text."""
    if not raw_response or not raw_response.strip():
        raise ValueError("Groq returned an empty response.")

    cleaned = raw_response.strip()

    # Remove optional Markdown JSON fences.
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    cleaned = cleaned.strip()

    # First try the complete response.
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

     # If there is extra text around JSON, try parsing the JSON object portion.
    start = cleaned.find("{")
    end = cleaned.rfind("}")

    if start != -1 and end > start:
        candidate = cleaned[start:end + 1]
        try:
            return json.loads(candidate)
        except json.JSONDecodeError as error:
            raise ValueError(
                "Groq returned malformed or incomplete JSON. "
                "The response may have been truncated."
            ) from error



    raise ValueError("Groq response did not contain a complete JSON object.")

# --------------------------------------------------
# STEP 5: ANALYZE LOGS WITH THE LOG ANALYZER AGENT
# --------------------------------------------------

def investigate_logs(logs):
    print("\nSending logs to AI for investigation...")

    # Extract tracebacks in Python so we don't need to send them back in AI output.
    traceback_blocks = extract_tracebacks(logs)



    # Create a compact log input for the model.
    # Original logs remain available for local evidence verification.
    prompt = f"""
You are a Log Analyzer Agent for software production incidents.
Analyze the application logs and return a concise investigation report.

ORIGINAL LOGS:
{logs}
RULES:
- Detect every distinct error type and message.
- Do not invent errors, causes, or evidence.
- Keep hypotheses short and cautious; hypotheses are not confirmed facts.
- Do not include full traceback blocks or repeat large log sections.
- Evidence must be a short exact log line (prefer the exception message line).
- Keep incident_summary to 1-2 sentences.
- Return at most 3 hypotheses, 3 missing_information items, and 3 debugging_steps.
- Use confidence as a short label: low, medium, or high.
- Return ONLY a complete valid JSON object. No Markdown fences or extra text.
- Do not stop before closing the JSON object.

Return exactly these keys and value types:
{{
  "incident_summary": "short summary",
  "errors_found": ["ExceptionType: error message"],
  "evidence": ["short exact log line"],
  "hypotheses": ["short hypothesis"],
  "confidence": "low/medium/high",
  "missing_information": ["information needed"],
  "debugging_steps": ["recommended check"]
}}
"""

     # Make the response small to reduce the chance of token-limit truncation.
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        max_tokens=1800,
        response_format={"type": "json_object"}
    )

    if not response.choices:
        raise ValueError("Groq returned no completion choices.")

    choice = response.choices[0]
    ai_response = choice.message.content

    # Finish-reason and token diagnostics for debugging.
    print("\nFinish reason:", choice.finish_reason)
    if response.usage:
        print("Completion tokens:", response.usage.completion_tokens)
        print("Prompt tokens:", response.usage.prompt_tokens)

    print("\nRAW AI RESPONSE:")
    print(repr(ai_response))

     # Robustly parse JSON; if it fails, retry once with a smaller request.
    try:
        report = parse_json_response(ai_response)
    except ValueError as first_error:
        print("Initial JSON parsing failed:", first_error)
        print("Retrying once with a shorter output request...")

        retry_prompt = f"""
Analyze these logs. Return ONLY valid JSON, with no Markdown and no full tracebacks.
Keep every field concise and complete. Do not exceed 2 items per list.
Required JSON keys:
incident_summary, errors_found, evidence, hypotheses, confidence,
missing_information, debugging_steps.

Logs:
{logs}
"""

        retry_response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[{"role": "user", "content": retry_prompt}],
            temperature=0.1,
            max_tokens=1200,
            response_format={"type": "json_object"}
        )

        if not retry_response.choices:
            raise ValueError("Groq returned no choices on retry.")

        retry_choice = retry_response.choices[0]
        ai_response = retry_choice.message.content
        print("\nRetry finish reason:", retry_choice.finish_reason)
        if retry_response.usage:
            print("Retry completion tokens:", retry_response.usage.completion_tokens)
        print("\nRETRY RAW AI RESPONSE:")
        print(repr(ai_response))

        report = parse_json_response(ai_response)

        # Ensure expected fields exist and have sensible types.
    expected_list_fields = [
        "errors_found",
        "evidence",
        "hypotheses",
        "missing_information",
        "debugging_steps"
    ]

    for field in expected_list_fields:
        if field not in report or not isinstance(report[field], list):
            raise ValueError(f"Log Analyzer returned invalid field: {field}")
        if not all(isinstance(item, str) for item in report[field]):
            raise ValueError(f"All items in {field} must be strings.")

    if not isinstance(report.get("incident_summary"), str):
        raise ValueError("Log Analyzer incident_summary must be a string.")

    if not isinstance(report.get("confidence"), str):
        report["confidence"] = "low"

         # Tracebacks are extracted locally for debugging, but are not added to
    # the report passed to the RCA Agent to avoid bloating its prompt.


    print("\nLog Analyzer JSON parsed and validated successfully!")
    return report


# --------------------------------------------------
# STEP 6: STANDALONE TEST
# --------------------------------------------------

if __name__ == "__main__":
    print("\n========== LOG ANALYZER AGENT ==========")
    logs = read_logs()
    investigation_report = investigate_logs(logs)
    print("\nLOG ANALYZER REPORT:\n")
    print(json.dumps(investigation_report, indent=4))
