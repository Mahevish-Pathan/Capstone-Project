import streamlit as st
import requests

from components.source import show_sources
from session.session_history import save_session, load_sessions


BACKEND_URL = "http://backend:8000/chat"


# --------------------------------------------------
# Previous Session History Viewer
# --------------------------------------------------

def show_previous_sessions():

    st.sidebar.subheader("🗂 Previous Sessions")

    sessions = load_sessions()

    if not sessions:
        st.sidebar.info("No previous sessions available")
        return

    for session_id, data in sessions.items():

        created_time = data.get(
            "created_at",
            "Unknown"
        )

        if st.sidebar.button(
            f"Session {session_id[:8]} | {created_time}",
            key=f"session_{session_id}"
        ):

            st.session_state.old_session_messages = (
                data.get("messages", [])
            )

            st.session_state.show_old_session = True



# --------------------------------------------------
# Display Old Session
# --------------------------------------------------

def display_old_session():

    if st.session_state.get("show_old_session"):

        st.subheader("📜 Previous Session Chat")

        old_messages = st.session_state.get(
            "old_session_messages",
            []
        )

        if not old_messages:
            st.info("No messages found")
            return

        for message in old_messages:

            with st.chat_message(message["role"]):

                st.markdown(
                    message["content"]
                )

                if (
                    message["role"] == "assistant"
                    and "sources" in message
                ):

                    show_sources(
                        message["sources"]
                    )

        st.divider()



# --------------------------------------------------
# Format Sources
# --------------------------------------------------

def _format_sources(data: dict):

    source_list = []

    if "sources" not in data:
        return source_list


    for source in data["sources"]:

        file_name = source.get(
            "source",
            source.get(
                "file",
                "Unknown"
            )
        )

        page = source.get(
            "page",
            "N/A"
        )

        source_list.append(
            f"{file_name} (Page {page})"
        )


    return source_list



# --------------------------------------------------
# Main Chat
# --------------------------------------------------

def render_chat():

    st.title("💬 MediAssist Chatbot")


    show_previous_sessions()

    display_old_session()



    if st.session_state.get(
        "session_reset_notice"
    ):

        st.info(
            st.session_state.session_reset_notice
        )

        st.session_state.session_reset_notice = None



    max_questions = st.session_state.get(
        "max_questions",
        20
    )


    remaining = st.session_state.get(
        "questions_remaining",
        max_questions
    )


    st.caption(
        f"Current Session: {remaining}/{max_questions} questions remaining"
    )



    # ---------------------------------
    # Current Conversation
    # ---------------------------------

    for message in st.session_state.messages:

        with st.chat_message(
            message["role"]
        ):

            st.markdown(
                message["content"]
            )


            if (
                message["role"] == "assistant"
                and "sources" in message
            ):

                show_sources(
                    message["sources"]
                )



    # ---------------------------------
    # User Question
    # ---------------------------------

    user_question = st.chat_input(
        "Ask a medical question..."
    )


    if user_question:


        user_msg = {

            "role": "user",

            "content": user_question

        }



        try:


            payload = {

                "query": user_question

            }



            if st.session_state.get(
                "session_id"
            ):

                payload["session_id"] = (
                    st.session_state.session_id
                )



            # FIXED API CALL
            response = requests.post(

                BACKEND_URL,

                json=payload,

                timeout=120

            )



            response.raise_for_status()


            data = response.json()



            # ---------------------------------
            # Session Limit Handling
            # ---------------------------------

            if data.get(
                "session_reset"
            ):


                old_session_id = (
                    st.session_state.get(
                        "session_id"
                    )
                )


                if old_session_id:


                    save_session(

                        old_session_id,

                        st.session_state.messages

                    )



                st.session_state.messages = []


                st.session_state.session_reset_notice = (
                    "Previous session completed 20 questions. "
                    "New session started. "
                    "Previous chat saved."
                )




            # ---------------------------------
            # Update Session
            # ---------------------------------

            st.session_state.session_id = (
                data.get(
                    "session_id"
                )
            )


            st.session_state.questions_remaining = (
                data.get(
                    "questions_remaining",
                    20
                )
            )


            st.session_state.max_questions = (
                data.get(
                    "max_questions",
                    20
                )
            )



            answer = data.get(
                "answer",
                "No answer received"
            )



            assistant_msg = {

                "role": "assistant",

                "content": answer,

                "sources": _format_sources(data)

            }



            st.session_state.messages.extend(
                [
                    user_msg,
                    assistant_msg
                ]
            )



        except Exception as e:


            st.session_state.messages.append(
                user_msg
            )


            st.session_state.messages.append(

                {

                    "role": "assistant",

                    "content": f"Error: {str(e)}",

                    "sources": []

                }

            )



        st.rerun()