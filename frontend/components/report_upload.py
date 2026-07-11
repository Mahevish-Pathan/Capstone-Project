import streamlit as st
import requests

BACKEND_URL = "http://backend:8000/chat"


def render_report_upload():

    st.subheader("📄 Medical Report Analysis")

    uploaded_file = st.file_uploader(
        "Upload Prescription / Medical Report",
        type=["png", "jpg", "jpeg", "pdf"]
    )

    if uploaded_file:

        files = {
            "file": (
                uploaded_file.name,
                uploaded_file,
                uploaded_file.type
            )
        }

        if st.button("Analyze Report"):

            with st.spinner("Analyzing..."):

                response = requests.post(
                    f"{"http://backend:8000/analyze-report"}/analyze-report",
                    files=files
                )

            if response.status_code != 200:
                st.error("Backend Error")
                st.text(response.text)
                return

            data = response.json()

            st.success("Medical Report Processed Successfully")

            st.text_area(
                "OCR Extracted Text",
                data.get("ocr_text", ""),
                height=250
            )

            st.subheader("Analysis")

            st.write(data.get("answer", ""))

            st.divider()

            st.subheader("📚 Source Information")

            source_type = data.get(
                "source_type",
                "Unknown"
            )

            st.write(
                f"**Source Type:** {source_type}"
            )

            sources = data.get(
                "sources",
                []
            )

            if len(sources) > 0:

                for src in sources:

                    st.write(
                        f"**Source:** {src.get('source')}"
                    )

                    st.write(
                        f"**Page:** {src.get('page')}"
                    )

            else:

                st.warning(
                    "No source information available."
                )