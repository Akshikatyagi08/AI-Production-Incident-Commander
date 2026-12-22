
import json
from pathlib import Path

from agents.log_analyzer import read_logs, investigate_logs
from agents.root_cause_agent import analyze_root_cause
from agents.incident_severity_agent import assess_severity
from agents.workflow_utils import execute_agent_with_retry , determine_incident_pathway , decide_next_action
from agents.incident_memory import (
    create_incident_memory,
    save_incident_to_memory,
    load_incidents_from_memory,
    find_similar_incidents,
    extract_historical_knowledge

)


# --------------------------------------------------
# STEP 1: PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

REPORTS_DIR = PROJECT_ROOT / "reports"

REPORT_FILE = REPORTS_DIR / "incident_report.json"


# --------------------------------------------------
# STEP 2: SAVE FINAL REPORT
# --------------------------------------------------

def save_report(report):

    REPORTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(REPORT_FILE, "w", encoding="utf-8") as file:

        json.dump(
            report,
            file,
            indent=4
        )

    print("\nFinal incident report saved to:")
    print(REPORT_FILE)


# --------------------------------------------------
# STEP 3: INCIDENT WORKFLOW
# --------------------------------------------------

def run_incident_workflow():

    print("\n========== AI PRODUCTION INCIDENT COMMANDER ==========")

    logs = read_logs()

    if not logs:
        print("\nNo application logs found.")
        return None

    # --------------------------------------------------
    # AGENT 1: LOG ANALYZER
    # --------------------------------------------------

    log_result = execute_agent_with_retry(
        "Log Analyzer Agent",
        investigate_logs,
        logs
    )

    investigation_report = log_result["result"]

    # Shared Workflow Context

    workflow_context = {
    "logs": logs,
    "log_analysis": investigation_report,
    "root_cause_analysis": None,
    "severity_assessment": None
}

    print("\nWorkflow Context initialized!")
    print("Available data:", list(workflow_context.keys()))

     # Workflow Decision History

    decision_history = []

    # Stop if Log Analyzer failed
    log_decision = decide_next_action(log_result)

    print("\nLog Analyzer Decision:")
    print("Action:", log_decision["next_action"])
    print("Reason:", log_decision["reason"])

    decision_history.append({
        "stage": "log_analysis",
        "action": log_decision["next_action"],
        "reason": log_decision["reason"]
    })

    if log_decision["next_action"] == "stop_workflow":

        final_report = {
            "project": "AI Production Incident Commander",
            "status": "failed",
            "log_analysis": None,
            "root_cause_analysis": None,
            "severity_assessment": None,
            "agent_execution": {
                "log_analyzer": log_result,
                "root_cause_agent": None,
                "severity_agent": None
            }
        }

        save_report(final_report)

        print("\nWorkflow stopped because Log Analyzer failed.")

        return final_report

    print("\nLOG ANALYZER REPORT:\n")

    print(json.dumps(
        investigation_report,
        indent=4
    ))

    # --------------------------------------------------
    # INCIDENT MEMORY: SEARCH PAST INCIDENTS
    # --------------------------------------------------

    print("\n========== INCIDENT MEMORY SEARCH ==========")

    current_errors = investigation_report.get(
        "errors_found", []
    )

    similar_incidents = find_similar_incidents(
        current_errors
    )
    # Extract useful knowledge from past incidents

    historical_knowledge = extract_historical_knowledge(
    similar_incidents
    )

    workflow_context["historical_knowledge"] = historical_knowledge

    print("\nHistorical knowledge extracted:", len(historical_knowledge))

    workflow_context["similar_incidents"] = similar_incidents

    if similar_incidents:

        print("\nSimilar Past Incidents Found:")

        for match in similar_incidents:

            past_incident = match["incident"]

            print("\nIncident ID:", past_incident.get("incident_id"))
            print("Summary:", past_incident.get("incident_summary"))
            print("Severity:", past_incident.get("severity"))
            print("Matched Errors:", match["matched_errors"])

    else:

        print("\nNo similar past incidents found.")


       # --------------------------------------------------
    # AGENT 2: ROOT CAUSE ANALYSIS
    # --------------------------------------------------

    rca_result = execute_agent_with_retry(
        "Root Cause Analysis Agent",
        analyze_root_cause,
        logs,
        investigation_report,
        historical_knowledge
    )

    # Fallback report if RCA fails
    if rca_result["status"] == "failed":

        rca_report = {
            "confirmed_facts": [],
            "possible_root_causes": [],
            "supporting_evidence": [],
            "missing_information": [
                "RCA Agent failed to complete investigation"
            ],
            "recommended_checks": [],
            "conclusion_status": "inconclusive"
        }

        print("\nRCA Agent failed.")
        print("Fallback report created.")

    else:

        rca_report = rca_result["result"]

        print("\nRCA REPORT:\n")

        print(json.dumps(
            rca_report,
            indent=4
        ))

    # Store RCA report in workflow context
    workflow_context["root_cause_analysis"] = rca_report

        # --------------------------------------------------
    # AGENT 3: SEVERITY ASSESSMENT
    # --------------------------------------------------

    severity_decision = decide_next_action(
        log_result,
        rca_result
    )

    print("\nSeverity Decision:")
    print("Action:", severity_decision["next_action"])
    print("Reason:", severity_decision["reason"])
    decision_history.append({
        "stage": "root_cause_analysis",
        "action": severity_decision["next_action"],
        "reason": severity_decision["reason"]
    })

    if severity_decision["next_action"] == "run_severity":

        severity_result = execute_agent_with_retry(
            "Incident Severity Agent",
            assess_severity,
            logs,
            investigation_report,
            rca_report
        )

        severity_report = severity_result["result"]

        workflow_context["severity_assessment"] = severity_report

        if severity_result["status"] == "success":

            print("\nSEVERITY REPORT:\n")

            print(json.dumps(
                severity_report,
                indent=4
            ))

    else:

        print("\nSeverity Agent skipped.")

        severity_result = {
            "agent": "Incident Severity Agent",
            "status": "skipped",
            "result": None,
            "error": severity_decision["reason"],
            "attempts": 0
        }

        severity_report = None

        workflow_context["severity_assessment"] = None
        # --------------------------------------------------
    # STEP 4: INCIDENT DECISION PATHWAY
    # --------------------------------------------------

    incident_pathway = None

    if severity_result["status"] == "success":

        incident_pathway = determine_incident_pathway(
            severity_report
        )

        print("\n========== INCIDENT DECISION ==========")

        print("Pathway:", incident_pathway["pathway"])
        print("Reason:", incident_pathway["reason"])

    else:

        print("\nIncident pathway skipped.")
        print("Severity assessment was not completed.")


    # --------------------------------------------------
    # STEP 5: DETERMINE WORKFLOW STATUS
    # --------------------------------------------------

    if (
        rca_result["status"] == "success"
        and severity_result["status"] == "success"
    ):

        workflow_status = "completed"

    else:

        workflow_status = "partial"

# --------------------------------------------------
# INCIDENT MEMORY: SAVE COMPLETED INCIDENT
# --------------------------------------------------

    print("\n========== SAVING INCIDENT TO MEMORY ==========")


    incident_memory = create_incident_memory(

        investigation_report,
        rca_report,
        severity_report,
        incident_pathway
)


    save_incident_to_memory(incident_memory)




    # --------------------------------------------------
    # STEP 6: COMBINE ALL REPORTS
    # --------------------------------------------------
    # First, create execution history
    workflow_context["execution_history"] = [
        {
            "agent": log_result["agent"],
            "status": log_result["status"],
            "attempts": log_result.get("attempts", 1)
        },
        {
            "agent": rca_result["agent"],
            "status": rca_result["status"],
            "attempts": rca_result.get("attempts", 1)
        },
        {
            "agent": severity_result["agent"],
            "status": severity_result["status"],
            "attempts": severity_result.get("attempts", 1)
        }
    ]

    # Now combine all data into final report
    final_report = {
        "project": "AI Production Incident Commander",
        "status": workflow_status,

        "execution_history": workflow_context["execution_history"],
        "decision_history": decision_history,

        "log_analysis": workflow_context["log_analysis"],
        "root_cause_analysis": workflow_context["root_cause_analysis"],
        "severity_assessment": workflow_context["severity_assessment"],
        "incident_pathway": incident_pathway,

        "agent_execution": {
            "log_analyzer": log_result,
            "root_cause_agent": rca_result,
            "severity_agent": severity_result
        }
    }

    # --------------------------------------------------
    # STEP 7: SAVE REPORT
    # --------------------------------------------------

    save_report(final_report)

    print(f"\nWorkflow status: {workflow_status}")

    print("\n========== INVESTIGATION COMPLETED ==========")

    return final_report



# --------------------------------------------------
# STEP 7: MAIN ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    run_incident_workflow()
