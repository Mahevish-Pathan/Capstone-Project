import streamlit as st

from session.session_history import load_sessions



def render_history():

    st.subheader(
        "📝 Chat History"
    )


    sessions = load_sessions()


    if not sessions:

        st.info(
            "No previous sessions found."
        )

        return



    for session_id, data in sessions.items():


        with st.expander(
            f"Session: {session_id[:8]}..."
        ):


            st.write(
                "Created:",
                data["created_at"]
            )


            messages = data["messages"]


            for msg in messages:

                if msg["role"] == "user":

                    st.markdown(
                        f"👤 **User:** {msg['content']}"
                    )


                else:

                    st.markdown(
                        f"🤖 **MediAssist:** {msg['content']}"
                    )


            st.divider()