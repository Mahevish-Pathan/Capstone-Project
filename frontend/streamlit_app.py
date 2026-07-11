import streamlit as st

from components.sidebar import render_sidebar
from components.chatbox import render_chat
from components.history import render_history
from components.report_upload import render_report_upload

st.set_page_config(
    page_title="MediAssist AI",
    layout="wide"
)

# ----------------------------
# Session State
# ----------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "uploaded_files" not in st.session_state:
    st.session_state.uploaded_files = []

if "selected_question" not in st.session_state:
    st.session_state.selected_question = None

if "session_id" not in st.session_state:
    st.session_state.session_id = None

if "question_count" not in st.session_state:
    st.session_state.question_count = 0

if "questions_remaining" not in st.session_state:
    st.session_state.questions_remaining = 20

if "max_questions" not in st.session_state:
    st.session_state.max_questions = 20

if "session_reset_notice" not in st.session_state:
    st.session_state.session_reset_notice = None

# ----------------------------
# Sidebar Navigation
# ----------------------------

page = st.sidebar.radio(
    "Navigation",
    [
        "Chat",
        "Report Analysis"
    ]
)

# ----------------------------
# Layout
# ----------------------------

left_col, center_col, right_col = st.columns([1, 3, 1])

# ----------------------------
# Left Panel
# ----------------------------

with left_col:
    render_sidebar()

# ----------------------------
# Center Panel
# ----------------------------

with center_col:

    if page == "Chat":
        render_chat()

    elif page == "Report Analysis":
        render_report_upload()

# ----------------------------
# Right Panel
# ----------------------------

with right_col:

    st.subheader("Recent Questions")

    user_indices = [
        i for i, msg in enumerate(st.session_state.messages)
        if msg["role"] == "user"
    ]

    for index in reversed(user_indices):
        msg = st.session_state.messages[index]

        if st.button(
            msg["content"][:50],
            key=f"recent_{index}"
        ):

            st.session_state.selected_question = index
            st.rerun()

    render_history()