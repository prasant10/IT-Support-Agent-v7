import uuid
import streamlit as st
from langchain_core.messages import HumanMessage, AIMessage
from agent.graph import graph
from database.db import (
    init_db, get_employee, list_employees, list_all_tickets,
    update_ticket_status, get_ticket_status_history, ADMIN_STATUSES,
)
from config import OPENAI_CHAT_MODEL
from memory.long_term_memory import list_memories, forget_memories
from utils.logger import get_logger

logger = get_logger(__name__)
st.set_page_config(page_title="Agentic IT Support Assistant", page_icon="🎫", layout="wide")
init_db()

employees = list_employees()
if not employees:
    st.error("No active employees found. Check the employees.csv file in the project root.")
    st.stop()
employee_by_id = {employee["employee_id"]: employee for employee in employees}
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "tool_events" not in st.session_state:
    st.session_state.tool_events = []
if st.session_state.get("user_id") not in employee_by_id:
    st.session_state.user_id = employees[0]["employee_id"]

st.title("🎫 Agentic AI – IT Support Assistant")
st.caption(f"LangGraph · OpenAI ({OPENAI_CHAT_MODEL}) · SQLite · FAISS + BM25 · Long-term user memory")

with st.sidebar:
    st.subheader("Demo user profile")
    employee_options = [e["employee_id"] for e in employees if e["role"] == "employee"]
    admin_options = [e["employee_id"] for e in employees if e["role"] == "it_admin"]
    employee_default = st.session_state.get("employee_profile_id", employee_options[0])
    if employee_default not in employee_options:
        employee_default = employee_options[0]
    admin_default = st.session_state.get("it_admin_profile_id", admin_options[0])
    if admin_default not in admin_options:
        admin_default = admin_options[0]
    selected_employee = st.selectbox("Select Employee", employee_options,
        index=employee_options.index(employee_default),
        format_func=lambda eid: f"{eid} — {employee_by_id[eid]['full_name']}", key="employee_profile_select")
    selected_admin = st.selectbox("Select IT Admin", admin_options,
        index=admin_options.index(admin_default),
        format_func=lambda eid: f"{eid} — {employee_by_id[eid]['full_name']}", key="it_admin_profile_select")
    st.session_state.employee_profile_id = selected_employee
    st.session_state.it_admin_profile_id = selected_admin
    profile_type = st.radio("Active demo profile", ["Employee", "IT Admin"], horizontal=True,
                            key="active_profile_type")
    selected = selected_employee if profile_type == "Employee" else selected_admin
    if selected != st.session_state.user_id:
        st.session_state.user_id = selected
        st.session_state.thread_id = str(uuid.uuid4())
        st.session_state.chat_history = []
        st.session_state.tool_events = []
        st.rerun()
    employee = get_employee(st.session_state.user_id)
    st.caption(f"Current profile: **{employee['full_name']}**")
    st.caption(f"Role: **{'IT Admin' if employee['role'] == 'it_admin' else 'Employee'}**")
    #st.info("University demo profile selector. This simulates user roles; it is not authentication.")
    st.divider()
    st.subheader("Session")
    st.caption("Conversation / thread ID")
    st.code(st.session_state.thread_id[:12])
    if st.button("Clear / New conversation", use_container_width=True):
        st.session_state.thread_id = str(uuid.uuid4())
        st.session_state.chat_history = []
        st.session_state.tool_events = []
        st.rerun()
    st.divider()
    st.subheader("Long-term memory")
    st.caption("Save a fact by writing: Remember that ...")
    memories = list_memories(st.session_state.user_id)
    if memories:
        for memory in memories:
            st.write("• " + memory["memory_text"])
        if st.button("Forget all saved memories", use_container_width=True):
            forget_memories(st.session_state.user_id)
            st.rerun()
    else:
        st.caption("No saved memories for this profile.")
    st.divider()
    st.subheader("Available tools")
    st.markdown("- 📚 Knowledge Search\n- 🔎 Ticket Lookup\n- 🎫 Ticket Creation\n- 🚨 Ticket Escalation (user-requested, after 4 hours)\n- 📝 Ticket Update (IT Admin only)\n- 🔒 Ticket Closure Request (employee)")

# IT Admin dashboard is displayed only for the five CSV-designated demo IT admins.
if employee["role"] == "it_admin":
    st.header("🛠️ IT Admin Dashboard")
    st.caption("Review all employee tickets and update their status. Each change is recorded in the ticket audit history.")
    tickets = list_all_tickets()
    if tickets:
        st.metric("Total tickets", len(tickets))
        st.dataframe(tickets, use_container_width=True, hide_index=True)
        st.subheader("Update ticket status")
        ticket_ids = [ticket["ticket_id"] for ticket in tickets]
        ticket_map = {ticket["ticket_id"]: ticket for ticket in tickets}
        selected_ticket_id = st.selectbox(
            "Select ticket",
            ticket_ids,
            format_func=lambda ticket_id: f"{ticket_id} — {ticket_map[ticket_id]['employee_name'] or ticket_map[ticket_id]['employee_id']} — {ticket_map[ticket_id]['status']}",
        )
        selected_ticket = ticket_map[selected_ticket_id]
        with st.form("admin_ticket_update_form"):
            st.write(f"**Current status:** {selected_ticket['status']}")
            allowed_statuses = list(ADMIN_STATUSES)
            if not selected_ticket.get("closure_requested_at"):
                allowed_statuses.remove("Closed")
            current_status = selected_ticket["status"]
            if current_status == "Closure Requested":
                current_status = "Resolved"
            new_status = st.selectbox(
                "New status", allowed_statuses,
                index=allowed_statuses.index(current_status) if current_status in allowed_statuses else 0,
                help="Closed is available only after the employee has requested closure.",
            )
            admin_note = st.text_area("Admin update / resolution note", placeholder="Describe the action taken or resolution...")
            submitted = st.form_submit_button("Update ticket", type="primary")
            if submitted:
                result = update_ticket_status(st.session_state.user_id, selected_ticket_id, new_status, admin_note)
                if result["success"]:
                    st.success(f"{selected_ticket_id} updated: {result['old_status']} → {result['new_status']}")
                    st.rerun()
                else:
                    st.error(result["message"])
        with st.expander(f"Status change history — {selected_ticket_id}"):
            history = get_ticket_status_history(selected_ticket_id)
            if history:
                st.dataframe(history, use_container_width=True, hide_index=True)
            else:
                st.caption("No administrator status changes have been recorded for this ticket yet.")
    else:
        st.info("No tickets have been created yet.")
    st.divider()

st.subheader("AI Support Assistant")
for item in st.session_state.chat_history:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])

with st.expander("Tool / action activity", expanded=False):
    if st.session_state.tool_events:
        for event in st.session_state.tool_events[-20:]:
            st.write(event)
    else:
        st.caption("Tool activity will appear here.")

prompt = st.chat_input("Ask about VPN, laptop, email, or an existing ticket...")
if prompt:
    st.session_state.chat_history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    try:
        config = {"configurable": {"thread_id": st.session_state.thread_id}}
        result = graph.invoke({"messages": [HumanMessage(content=prompt)], "user_id": st.session_state.user_id}, config=config)
        tool_messages = [m for m in result.get("messages", []) if getattr(m, "type", "") == "tool"]
        for message in tool_messages:
            st.session_state.tool_events.append(f"Tool: {getattr(message, 'name', 'unknown')} | {str(message.content)[:350]}")
        answer = next((m.content for m in reversed(result.get("messages", [])) if isinstance(m, AIMessage) and m.content),
                      "I couldn't generate a response. Please try again.")
        st.session_state.chat_history.append({"role": "assistant", "content": answer})
        with st.chat_message("assistant"):
            st.markdown(answer)
    except Exception:
        logger.exception("Chat request failed")
        answer = "The request failed. Check your OpenAI API key, API access and application logs, then try again."
        st.session_state.chat_history.append({"role": "assistant", "content": answer})
        with st.chat_message("assistant"):
            st.error(answer)
