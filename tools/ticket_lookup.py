from typing import Annotated
from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState
from database.db import get_employee, find_tickets

@tool
def ticket_lookup(employee_id: Annotated[str, InjectedState("user_id")], keyword: str = "") -> str:
    """Look up tickets belonging only to the currently selected demo employee. The employee ID is injected by the graph, not chosen by the model."""
    employee_id = (employee_id or "").strip().upper()
    employee = get_employee(employee_id)
    if not employee:
        return "No employee profile found for the current session. Please check the selected profile."
    tickets = find_tickets(employee_id, keyword)
    if not tickets:
        return f"No matching tickets found for your selected profile ({employee_id})."
    return "\n".join([f"Employee: {employee['full_name']} ({employee_id})"] + [
        f"{t['ticket_id']} | {t['category']} | Status: {t['status']} | Priority: {t['priority']} | Created: {t['created_at']} | Description: {t['description']} | Last admin update: {t.get('updated_at') or 'None'} | Resolution/update notes: {t.get('resolution_notes') or 'None'} | Closure request: {'Pending IT Admin approval' if t.get('closure_requested_at') else 'Not requested'}" for t in tickets[:10]
    ])
