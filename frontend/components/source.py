import streamlit as st


def show_sources(sources):

    if not sources:
        return

    with st.expander("📄 Sources"):

        for source in sources:

            st.write(source)