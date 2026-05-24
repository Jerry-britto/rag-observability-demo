import streamlit as st
import requests
import os

BACKEND_URL = os.getenv("RAG_BACKEND_URL", "http://localhost:8000")

st.set_page_config(page_title="BetterDB RAG Demo", layout="wide")
st.title("BetterDB RAG Demo (Streamlit UI)")

st.sidebar.header("PDF Ingestion")
with st.sidebar.form("ingest_form"):
    pdf_file = st.file_uploader("Upload PDF", type=["pdf"])
    user_id = st.text_input("User ID", value="demo")
    ingest_btn = st.form_submit_button("Ingest PDF")
    if ingest_btn and pdf_file:
        files = {"file": (pdf_file.name, pdf_file, "application/pdf")}
        headers = {"X-User-ID": user_id}
        resp = requests.post(f"{BACKEND_URL}/ingest", files=files, headers=headers)
        if resp.ok:
            st.sidebar.success(f"Ingested: {pdf_file.name}")
            st.sidebar.json(resp.json())
        else:
            st.sidebar.error(f"Error: {resp.text}")

st.header("Ask a Question")
with st.form("query_form"):
    query = st.text_area("Your question:")
    session_id = st.text_input("Session ID", value="default")
    user_id = st.text_input("User ID (for query)", value="demo", key="query_user_id")
    submit_btn = st.form_submit_button("Ask")

if submit_btn and query:
    payload = {"query": query, "session_id": session_id}
    headers = {"X-User-ID": user_id}
    resp = requests.post(f"{BACKEND_URL}/query", json=payload, headers=headers)
    if resp.ok:
        result = resp.json()
        st.success(result.get("response", "No response"))
        st.write("**Cache hit:**", result.get("cache_hit"))
        st.write("**Docs used:**", result.get("docs_used"))
        st.write("**Latency (ms):**", result.get("latency_ms"))
    else:
        st.error(f"Error: {resp.text}")

st.sidebar.header("Stats & Health")
if st.sidebar.button("Show Stats"):
    resp = requests.get(f"{BACKEND_URL}/stats")
    if resp.ok:
        st.sidebar.json(resp.json())
    else:
        st.sidebar.error(f"Error: {resp.text}")
if st.sidebar.button("Health Check"):
    resp = requests.get(f"{BACKEND_URL}/health")
    if resp.ok:
        st.sidebar.json(resp.json())
    else:
        st.sidebar.error(f"Error: {resp.text}")
