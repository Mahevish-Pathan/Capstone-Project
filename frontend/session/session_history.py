import json
import os
from datetime import datetime


SESSION_FILE = "session/chat_history.json"


def save_session(
    session_id,
    messages
):

    os.makedirs(
        "session",
        exist_ok=True
    )

    history = load_sessions()


    history[session_id] = {

        "created_at":
            str(datetime.now()),

        "messages":
            messages
    }


    with open(
        SESSION_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            history,
            f,
            indent=4,
            ensure_ascii=False
        )



def load_sessions():

    if not os.path.exists(
        SESSION_FILE
    ):
        return {}


    with open(
        SESSION_FILE,
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)