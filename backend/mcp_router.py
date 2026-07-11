import json
import re

from app.backend.mcp_client import (
    get_patient_history,
    get_lab_results,
    get_payment_summary,
    search_patients
)


def _extract_patient_id(query):
    patterns = [
        r"patient\s*(?:id)?\s*[:#-]?\s*(\d+)",
        r"\bid\s*[:#-]?\s*(\d+)",
        r"\b(\d+)\b"
    ]

    for pattern in patterns:
        match = re.search(pattern, query, re.IGNORECASE)
        if match:
            return int(match.group(1))

    return None


def _format_database_answer(title, data):
    if isinstance(data, dict):
        if data.get("status") == "error":
            return data.get("message", "Database query failed.")

        if data.get("status") == "not_found":
            return data.get("message", "No matching database record found.")

        if "answer" in data:
            return data["answer"]

    return f"{title}:\n{json.dumps(data, indent=2, default=str)}"


def _database_response(title, data):
    return {
        "answer": _format_database_answer(title, data),
        "source_type": "PostgreSQL Database",
        "sources": [
            {
                "source": "PostgreSQL Database",
                "table": data.get("table", "-") if isinstance(data, dict) else "-",
                "page": "-"
            }
        ],
        "data": data
    }


def handle_mcp_query(query):
    normalized_query = query.lower()

    asks_patient_history = (
        "patient history" in normalized_query
        or "medical history" in normalized_query
        or ("history" in normalized_query and "patient" in normalized_query)
        or "patient details" in normalized_query
        or "patient info" in normalized_query
    )

    if asks_patient_history:
        patient_id = _extract_patient_id(query)

        if patient_id is None:
            return _database_response(
                "Patient history",
                {
                    "status": "error",
                    "message": "Please include a patient id for patient history."
                }
            )

        return _database_response(
            "Patient history",
            get_patient_history(patient_id)
        )

    if "lab result" in normalized_query or "lab report" in normalized_query:
        patient_id = _extract_patient_id(query)

        if patient_id is None:
            return _database_response(
                "Lab results",
                {
                    "status": "error",
                    "message": "Please include a patient id for lab results."
                }
            )

        return _database_response(
            "Lab results",
            get_lab_results(patient_id)
        )

    if "payment" in normalized_query or "billing" in normalized_query or "bill" in normalized_query:
        patient_id = _extract_patient_id(query)

        if patient_id is None:
            return _database_response(
                "Payment summary",
                {
                    "status": "error",
                    "message": "Please include a patient id for billing or payment details."
                }
            )

        return _database_response(
            "Payment summary",
            get_payment_summary(patient_id)
        )

    if "search patient" in normalized_query:
        name = re.sub(r"search patient", "", query, flags=re.IGNORECASE).strip()

        return _database_response(
            "Patient search",
            search_patients(name)
        )

    return None
