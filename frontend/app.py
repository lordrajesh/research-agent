import streamlit as st
import requests

BACKEND_URL = "http://localhost:8000"

st.set_page_config(page_title="Research Agent", page_icon="🔬")
st.title("🔬 AI Research Agent")
st.caption("Powered by LangGraph — autonomously searches, evaluates, and writes reports")

st.header("Enter a Research Topic")
topic = st.text_input("Topic:", placeholder="Impact of AI on healthcare")

if st.button("Start Research") and topic:
    with st.spinner("Agent is researching... this may take a minute"):
        response = requests.post(
            f"{BACKEND_URL}/research",
            json={"topic": topic},
            timeout=120  # research takes time
        )
        result = response.json()

    if result.get("error"):
        st.error(result.get("error"))
    else:
        st.success(f"✅ Research complete! Completed {result.get('loops_completed')} search loops")

        st.subheader("Research Report")
        st.markdown(result.get("report"))