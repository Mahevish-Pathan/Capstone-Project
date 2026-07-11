import requests

BACKEND_URL = "http://backend:8000/chat"


def upload_pdf(files):

    return requests.post(
        f"{BACKEND_URL}/upload",
        files=files
    )


def ask_question(question, session_id=None):

    payload = {"query": question}
    if session_id:
        payload["session_id"] = session_id

    return requests.post(
        f"{BACKEND_URL}/chat",
        json=payload
    )