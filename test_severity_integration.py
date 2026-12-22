
from agents.log_analyzer import read_logs, investigate_logs
from agents.root_cause_agent import analyze_root_cause
from agents.incident_severity_agent import assess_severity


print("\n========== SEVERITY INTEGRATION TEST ==========\n")

# Step 1: Read original application logs
logs = read_logs()

# Step 2: Run Log Analyzer
print("\n========== LOG ANALYZER ==========")
log_analyzer_report = investigate_logs(logs)

# Step 3: Run Root Cause Analysis Agent
print("\n========== RCA AGENT ==========")
rca_report = analyze_root_cause(logs, log_analyzer_report)

# Step 4: Run Severity Agent + Validator
print("\n========== SEVERITY AGENT ==========")
severity_report = assess_severity(
    logs,
    log_analyzer_report,
    rca_report
)

# Step 5: Display final severity report
print("\n========== FINAL SEVERITY REPORT ==========")

print(severity_report)

print("\n========== INTEGRATION TEST PASSED ==========")
