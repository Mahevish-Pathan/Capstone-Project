import streamlit as st

def render_sidebar():
    st.sidebar.header("📂 MediAssist Documents")

    # Initialize session state list if not already present
    if "uploaded_files" not in st.session_state:
        st.session_state.uploaded_files = []

    # File uploader
    uploaded_file = st.sidebar.file_uploader(
        "Upload PDF or Document",
        type=["pdf", "docx", "txt"],
        key="file_uploader"
    )

    # Add uploaded file to session state
    if uploaded_file is not None:
        if uploaded_file.name not in st.session_state.uploaded_files:
            st.session_state.uploaded_files.append(uploaded_file.name)

    st.sidebar.divider()

    # Show uploaded files
    st.sidebar.subheader("📄 Uploaded Files")
    if st.session_state.uploaded_files:
        for file in st.session_state.uploaded_files:
            st.sidebar.write(f"• {file}")
    else:
        st.sidebar.info("No files uploaded yet.")

    return uploaded_file
