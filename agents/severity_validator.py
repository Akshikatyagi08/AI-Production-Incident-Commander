
def validate_severity_report(severity_report):

    required_fields = [
        "severity",
        "priority",
        "impact",
        "urgency",
        "reasoning",
        "limitations"
    ]

    # 1. Check required fields
    for field in required_fields:
        if field not in severity_report:
            raise ValueError(f"Missing required field: {field}")

    # 2. Validate severity
    allowed_severities = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]

    if severity_report["severity"] not in allowed_severities:
        raise ValueError(
            f"Invalid severity: {severity_report['severity']}"
        )

    # 3. Validate priority
    allowed_priorities = ["P1", "P2", "P3", "P4"]

    if severity_report["priority"] not in allowed_priorities:
        raise ValueError(
            f"Invalid priority: {severity_report['priority']}"
        )

    # 4. Validate text fields
    text_fields = ["impact", "urgency", "reasoning"]

    for field in text_fields:
        if not isinstance(severity_report[field], str):
            raise ValueError(f"{field} must be a string")

        if not severity_report[field].strip():
            raise ValueError(f"{field} cannot be empty")

    # 5. Validate limitations
    if not isinstance(severity_report["limitations"], list):
        raise ValueError("Limitations must be a list")

    for item in severity_report["limitations"]:
        if not isinstance(item, str):
            raise ValueError("Every limitation must be a string")

    print("Severity report validation passed!")

    return True
