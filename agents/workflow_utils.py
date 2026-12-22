
def execute_agent(agent_name, agent_function, *args, **kwargs):

    print(f"\nStarting {agent_name}...")

    try:
        # Execute the agent
        result = agent_function(*args, **kwargs)

        print(f"{agent_name} completed successfully!")

        return {
            "agent": agent_name,
            "status": "success",
            "result": result,
            "error": None
        }

    except Exception as error:

        print(f"{agent_name} failed!")
        print(f"Error: {error}")

        return {
            "agent": agent_name,
            "status": "failed",
            "result": None,
            "error": f"{type(error).__name__}: {error}"
        }


import time


def execute_agent_with_retry(
    agent_name,
    agent_function,
    *args,
    max_attempts=3,
    retry_delay=2,
    **kwargs
):

    print(f"\nStarting {agent_name}...")

    for attempt in range(1, max_attempts + 1):

        print(f"\nAttempt {attempt}/{max_attempts}")

        try:

            result = agent_function(*args, **kwargs)

            print(f"{agent_name} completed successfully!")

            return {
                "agent": agent_name,
                "status": "success",
                "result": result,
                "error": None,
                "attempts": attempt
            }

        except Exception as error:

            print(f"Attempt {attempt} failed!")
            print(f"Error: {error}")

            # Retry only if attempts remain
            if attempt < max_attempts:

                print(f"Retrying in {retry_delay} seconds...")

                time.sleep(retry_delay)

            else:

                print("All retry attempts exhausted!")

                return {
                    "agent": agent_name,
                    "status": "failed",
                    "result": None,
                    "error": f"{type(error).__name__}: {error}",
                    "attempts": attempt
                }

            # --------------------------------------------------
# INCIDENT DECISION PATHWAY
# --------------------------------------------------

def determine_incident_pathway(severity_report):

    severity = severity_report["severity"]

    if severity in ["HIGH", "CRITICAL"]:

        return {
            "pathway": "urgent",
            "reason": f"{severity} severity incident requires urgent attention"
        }

    else:

        return {
            "pathway": "normal",
            "reason": f"{severity} severity incident follows normal investigation"
        }


# --------------------------------------------------
# WORKFLOW DECISION ENGINE
# --------------------------------------------------

def decide_next_action(log_result, rca_result=None):

    # Decision 1: Log Analyzer failed
    if log_result["status"] != "success":

        return {
            "next_action": "stop_workflow",
            "reason": "Log Analyzer failed. Investigation cannot continue."
        }

    # Decision 2: RCA has not run yet
    if rca_result is None:

        return {
            "next_action": "run_rca",
            "reason": "Log analysis completed successfully."
        }

    # Decision 3: RCA failed
    if rca_result["status"] != "success":

        return {
            "next_action": "skip_severity",
            "reason": "RCA failed. Severity assessment will be skipped."
        }

    # Decision 4: RCA succeeded
    return {
        "next_action": "run_severity",
        "reason": "RCA completed successfully."
    }