from typing import Any, Optional
from typing_extensions import TypedDict, Annotated
from langgraph.graph.message import add_messages

class SupportState(TypedDict, total=False):
    messages: Annotated[list[Any], add_messages]
    user_id: str
    employee_id: Optional[str]
    memory_context: str
    pending_ticket: Optional[dict]
    awaiting_confirmation: bool
    last_tool: Optional[str]
    error: Optional[str]
    _route: Optional[str]
