import json

# Load saved incident report
with open("reports/incident_report.json", "r") as file:
    report = json.load(file)


# TEST 1: Pathway exists
assert "incident_pathway" in report

pathway = report["incident_pathway"]


# TEST 2: Current MEDIUM incident
assert report["severity_assessment"]["severity"] == "MEDIUM"
assert pathway["pathway"] == "normal"


# TEST 3: Reason is saved
assert pathway["reason"]


print("\n========== PATHWAY REPORT TEST ==========")

print("Severity:", report["severity_assessment"]["severity"])
print("Pathway:", pathway["pathway"])
print("Reason:", pathway["reason"])

print("\nIncident pathway report test passed!")