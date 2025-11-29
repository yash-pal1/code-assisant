import streamlit as st
import requests
import os

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="Local GitHub Code Assistant", page_icon="🧑‍💻")

st.title("🧑‍💻 Local GitHub Code Assistant")
st.caption("Ask questions about your ingested GitHub repositories.")

if "messages" not in st.session_state:
    st.session_state["messages"] = []

# Sidebar: ingest repo
st.sidebar.header("Ingest GitHub Repo")
repo_url = st.sidebar.text_input("GitHub Repo URL")
repo_name = st.sidebar.text_input("Repo Name (optional)")

if st.sidebar.button("Ingest Repo"):
    if not repo_url:
        st.sidebar.error("Please provide a GitHub repo URL.")
    else:
        try:
            payload = {"repo_url": repo_url, "repo_name": repo_name or None}
            r = requests.post(f"{BACKEND_URL}/api/ingest/github", json=payload, timeout=600)
            r.raise_for_status()
            st.sidebar.success(r.json())
        except Exception as e:
            st.sidebar.error(str(e))

# show chat history
for m in st.session_state["messages"]:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

user_input = st.chat_input("Ask something about your code...")

if user_input:
    st.session_state["messages"].append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Thinking with your local model..."):
            try:
                payload = {"message": user_input, "top_k": 5}
                r = requests.post(f"{BACKEND_URL}/api/chat", json=payload, timeout=600)
                r.raise_for_status()
                data = r.json()
                answer = data["answer"]

                st.markdown(answer)
                st.session_state["messages"].append({"role": "assistant", "content": answer})

                with st.expander("Retrieved code snippets"):
                    for i, c in enumerate(data["context"], 1):
                        st.markdown(f"### Snippet {i}")
                        st.markdown(
                            f"**File**: `{c['metadata']['file_path']}` | **Repo**: `{c['metadata']['repo_name']}`")
                        st.code(c["content"])
            except Exception as e:
                st.error(str(e))
