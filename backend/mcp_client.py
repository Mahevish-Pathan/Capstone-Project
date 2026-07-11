import requests

from app.mcp.tools import (
    get_patient_history as get_patient_history_direct,
    get_lab_results as get_lab_results_direct,
    get_payment_summary as get_payment_summary_direct,
    search_patients as search_patients_direct
)

MCP_URL = "http://backend:8000/chat"


def _get_json(path, fallback):
    try:
        response = requests.get(
            f"{MCP_URL}{path}",
            timeout=3
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException:
        return fallback()


def get_patient_history(patient_id):
    return _get_json(
        f"/patient-history/{patient_id}",
        lambda: get_patient_history_direct(patient_id)
    )


def get_lab_results(patient_id):
    return _get_json(
        f"/lab-results/{patient_id}",
        lambda: get_lab_results_direct(patient_id)
    )


def get_payment_summary(patient_id):
    return _get_json(
        f"/payment-summary/{patient_id}",
        lambda: get_payment_summary_direct(patient_id)
    )


def search_patients(name):
    return _get_json(
        f"/search-patient/{name}",
        lambda: search_patients_direct(name)
    )
