import json
import os
from datetime import datetime
import uuid


MEMORY_FILE = "memory/incident_memory.json"


def save_incident_to_memory(incident):

    # Create memory folder if it does not exist
    os.makedirs("memory", exist_ok=True)

    # If memory file does not exist, initialize it
    if not os.path.exists(MEMORY_FILE):

        with open(MEMORY_FILE, "w") as file:
            json.dump({"incidents": []}, file, indent=4)

    # Load existing incident memory
    with open(MEMORY_FILE, "r") as file:
        memory_data = json.load(file)

    # Add new incident to the list
    memory_data["incidents"].append(incident)

    # Save updated memory
    with open(MEMORY_FILE, "w") as file:
        json.dump(memory_data, file, indent=4)

    print("Incident saved to memory successfully!")

def load_incidents_from_memory():

    # If memory file does not exist
    if not os.path.exists(MEMORY_FILE):

        print("Incident memory file not found.")

        return []

    # Read memory file
    with open(MEMORY_FILE, "r") as file:

        memory_data = json.load(file)

    # Extract incidents
    incidents = memory_data.get("incidents", [])

    print(f"Loaded {len(incidents)} incidents from memory.")

    return incidents

def create_incident_memory(
    log_report,
    rca_report,
    severity_report,
    incident_pathway
):

    incident = {
        "incident_id": str(uuid.uuid4()),
        "timestamp": datetime.now().isoformat(timespec="seconds"),

        "incident_summary": log_report.get(
            "incident_summary", "Summary unavailable"
        ),

        "severity": severity_report.get(
            "severity", "UNKNOWN"
        ),

        "root_cause": rca_report.get(
            "possible_root_causes", []
        ),

        "incident_pathway": (
            incident_pathway.get("pathway", "unknown")
            if incident_pathway
            else "unknown"
        ),

        "errors_found": log_report.get(
            "errors_found", []
        ),

        "recommended_checks": rca_report.get(
            "recommended_checks", []
        )
    }

    return incident


def normalize_error_text(error):

    # Convert error to lowercase
    error = error.lower()

    # Remove extra spaces
    error = error.strip()

    # Replace punctuation with spaces
    normalized_error = ""

    for character in error:

        if character.isalnum() or character.isspace():
            normalized_error += character

        else:
            normalized_error += " "

    # Remove extra spaces between words
    normalized_error = " ".join(normalized_error.split())

    return normalized_error


def calculate_error_similarity(error1, error2):

    # Normalize both errors
    error1 = normalize_error_text(error1)
    error2 = normalize_error_text(error2)

    # Convert errors into word sets
    words1 = set(error1.split())
    words2 = set(error2.split())

    # Handle empty errors
    if not words1 or not words2:
        return 0

    # Find common words
    common_words = words1.intersection(words2)

    # Calculate similarity
    similarity = len(common_words) / len(words1.union(words2))

    return similarity




def find_similar_incidents(current_errors):

    # Load previous incidents
    past_incidents = load_incidents_from_memory()

    similar_incidents = []

    # Normalize current errors
    current_errors = [
        normalize_error_text(error)
        for error in current_errors
    ]

    # Compare with past incidents
    for incident in past_incidents:

        past_errors = incident.get("errors_found", [])

        # Normalize historical errors
        normalized_past_errors = [
            normalize_error_text(error)
            for error in past_errors
        ]

        matched_errors = []

        # Compare current errors with past errors
        for current_error in current_errors:

            for past_error in normalized_past_errors:

                similarity_score = calculate_error_similarity(
                    current_error,
                    past_error
                )

                if similarity_score >= 0.5:
                    matched_errors.append(current_error)
                    break

        # If at least one error matches
        if matched_errors:

            similar_incidents.append({
                "incident": incident,
                "matched_errors": matched_errors,
                "match_count": len(matched_errors)
            })

    # Rank incidents by relevance
    similar_incidents.sort(
        key=lambda incident: incident["match_count"],
        reverse=True
    )

    # Select top 3 most relevant incidents
    similar_incidents = similar_incidents[:3]

    print(f"Found {len(similar_incidents)} similar incidents.")

    return similar_incidents


# --------------------------------------------------
# HISTORICAL KNOWLEDGE EXTRACTION
# --------------------------------------------------

def extract_historical_knowledge(similar_incidents):

    historical_knowledge = []

    for match in similar_incidents:

        incident = match["incident"]

        knowledge = {
            "incident_id": incident.get("incident_id"),
            "incident_summary": incident.get("incident_summary"),
            "severity": incident.get("severity"),
            "root_cause": incident.get("root_cause", []),
            "recommended_checks": incident.get(
                "recommended_checks", []
            ),
            "matched_errors": match.get("matched_errors", []),
            "match_count": match.get("match_count", 0)
        }

        historical_knowledge.append(knowledge)

    return historical_knowledge