# Project Documentation: Agentic AI – IT Support Assistant

## Objective
Build a modular IT support assistant that answers knowledge-base questions, looks up demo tickets and prepares tickets for creation after explicit user confirmation.

## Technology stack
Python, Streamlit, LangGraph, LangChain OpenAI integration, OpenAI chat model, OpenAI text embeddings, FAISS, BM25, SQLite and pytest.

## Memory design
**Conversation checkpoint memory:** LangGraph SQLite checkpointer persists the graph state and message history by `thread_id`.

**Long-term user memory:** `memory/long_term_memory.py` stores explicit user-approved facts in the `user_memories` SQLite table keyed by `user_id`. The graph loads those facts at the start of a turn and adds them to the model's system context. Memory can be listed, selectively forgotten or cleared.

**Streamlit UI state:** Used for rendering chat messages and current session identifiers; it is not the durable memory store.

## RAG design
Markdown loading → overlapping chunking → OpenAI embeddings → FAISS semantic search and BM25 lexical search → Reciprocal Rank Fusion → retrieved context passed to the LLM.

## Agent workflow
User message → dispatch/memory retrieval → OpenAI agent → conditional tool execution → tool result → final response. Ticket creation uses prepare/preview → explicit yes/no confirmation → deterministic SQLite insert.

## Privacy and security
The demo imports its 30 employee records from `employees.csv` into SQLite. The last five CSV rows receive the `it_admin` role and the remaining employees receive the `employee` role. The profile selector simulates identity selection; it is not real authentication. IT Admins can view all tickets and update ticket status through the admin dashboard. Each update is recorded in `ticket_status_history` with old/new status, admin ID, timestamp and note. Long-term memory is opt-in via `Remember that ...`; obvious credentials/secrets are rejected. Production requires authenticated identity, per-user authorization, secure key storage, retention/deletion policy, stronger sensitive-data detection and audit logging.

## Operational notes
OpenAI API calls require an API key and incur usage charges. The OpenAI embedding index is stored separately from the Ollama index; rebuild it with `python build_index.py`. SQLite files and API keys are excluded from the ZIP and `.gitignore`.


## Four-hour ticket escalation

A fourth tool, `ticket_escalation`, allows an employee to escalate an existing unresolved ticket after four hours from its creation timestamp. The database layer enforces the rule using UTC timestamps, calculates the remaining wait time for early requests, verifies ticket ownership, and prevents duplicate escalation. Successful escalation updates the same ticket to `Escalated` and records the escalation timestamp and reason. Existing databases are upgraded automatically with two nullable columns: `escalated_at` and `escalation_note`.


## Employee directory and IT Admin Dashboard

Employee data is loaded from `employees.csv` using the columns `employee_id`, `name`, `department` and `email_id`. The importer updates the SQLite employee directory at application startup. It assigns `it_admin` to the final five records in CSV order and `employee` to all other records. The Streamlit sidebar offers the imported active employees as demo profiles.

The IT Admin Dashboard is displayed when one of the five admin profiles is selected. It lists all tickets and provides a controlled status update form with an optional note. The database function validates the selected profile's role before applying an update. Each update is appended to `ticket_status_history`, providing a simple audit trail for the project demonstration. This role selector is a simulation, not a secure login mechanism.


## Ticket update and closure workflow

The application offers separate Employee and IT Admin profile dropdowns. IT Admins use the dedicated LangGraph `ticket_update` tool (also available from the IT Admin Dashboard) to change ticket status and add notes. Employees can use `ticket_close_request` to request closure only after the ticket is Resolved. This changes the status to `Closure Requested`; it does not close the ticket. An IT Admin must then use `ticket_update` to set the final `Closed` status. The database validates role, ticket ownership and the closure-request prerequisite, and records both admin updates and employee closure requests in `ticket_status_history`.
