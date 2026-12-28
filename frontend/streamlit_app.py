import uuid

import httpx
import streamlit as st

API = "http://127.0.0.1:8000"
USERS = {"Rahul Sharma (101)": 101, "Priya Patel (102)": 102,
         "Amit Verma (103)": 103, "Sneha Reddy (104)": 104,
         "Neha Singh (105)": 105}

st.title("Enterprise Assistant")
employee_id = USERS[st.sidebar.selectbox("Logged in as (demo)", list(USERS))]

# Changing user or clicking "New chat" starts a fresh conversation.
if st.sidebar.button("New chat") or st.session_state.get("user") != employee_id:
    st.session_state.update(user=employee_id, thread=str(uuid.uuid4()),
                            history=[], pending=None)


def call(path: str, body: dict):
    try:
        response = httpx.post(
            f"{API}{path}", json={**body, "thread_id": st.session_state.thread},
            headers={"X-API-Token": f"demo-token-{employee_id}"}, timeout=180)
        response.raise_for_status()
    except httpx.HTTPStatusError as error:
        st.error(error.response.json().get("detail", "Request failed"))
        return
    except httpx.HTTPError:
        st.error("Cannot reach the API. Is uvicorn running?")
        return
    data = response.json()
    if data["status"] == "approval_required":
        st.session_state.pending = data["actions"]
    else:
        st.session_state.pending = None
        st.session_state.history.append(("assistant", data["answer"]))
    st.rerun()


for role, text in st.session_state.history:
    st.chat_message(role).write(text)

if st.session_state.pending:
    st.warning("This action needs your approval")
    st.json(st.session_state.pending)
    yes, no = st.columns(2)
    if yes.button("Approve"):
        call("/approve", {"approved": True})
    if no.button("Reject"):
        call("/approve", {"approved": False})
elif message := st.chat_input("Ask about leave, policies or IT support"):
    st.session_state.history.append(("user", message))
    st.chat_message("user").write(message)
    call("/chat", {"message": message})
