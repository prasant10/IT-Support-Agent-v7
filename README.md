# Agentic AI – IT Support Assistant (OpenAI + Long-term Memory)

A modular college project using Python, Streamlit, LangGraph, OpenAI chat/embedding models, SQLite, FAISS and BM25.

## Main capabilities
- OpenAI chat model with LangChain tool calling.
- LangGraph tools: knowledge search, ticket lookup, ticket preparation, four-hour ticket escalation, employee ticket-closure request and IT Admin-only Ticket Update.
- Ticket creation only after a separate explicit yes/no confirmation step.
- RAG split into document loading, chunking, embeddings, FAISS vector store, BM25 retrieval and hybrid RRF retrieval.
- Conversation checkpoints persisted in SQLite using LangGraph's SQLite checkpointer.
- Employee directory imported from `employees.csv` into SQLite (30 employees). The last five CSV records are assigned the `it_admin` role; the other records are regular employees.
- IT Admin Dashboard for viewing all tickets, changing ticket status and recording status-change audit history.
- Long-term user memory persisted separately in SQLite and scoped by selected demo employee profile.
- Long-term memory is consent-based: users explicitly type `Remember that ...`. Users can type `Forget ...` or use the sidebar to clear saved memories.

## Architecture
```
app.py
  └── agent/graph.py (LangGraph orchestration + SQLite checkpointer)
        ├── agent/state.py
        ├── agent/prompts.py
        ├── tools/knowledge_search.py ── rag/service.py
        │                                  ├── document_loader.py
        │                                  ├── chunking.py
        │                                  ├── embeddings.py (OpenAI)
        │                                  ├── vector_store.py (FAISS)
        │                                  ├── bm25_retriever.py
        │                                  └── hybrid_retriever.py (RRF)
        ├── tools/ticket_lookup.py
        ├── tools/ticket_creation.py
        └── memory/long_term_memory.py ── database/user_memories table
```

## Setup (Windows PowerShell)
Use Python 3.11 or 3.12. OpenAI API usage is billed separately from a ChatGPT subscription.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
python -m pip install --upgrade pip
pip install -r requirements.txt
```
Edit `.env` and set `OPENAI_API_KEY` to your API key. Never commit `.env` or share the key.

Initialize the database and build the RAG index:
```powershell
python -c "from database.db import init_db; init_db(); print('Database and employee directory ready')"
python build_index.py
```

Run:
```powershell
streamlit run app.py
```

## How long-term memory works
1. Select a demo employee profile in the sidebar. The list is loaded from the SQLite employee directory, which is imported from `employees.csv`.
2. In chat, type `Remember that I prefer concise troubleshooting steps.`
3. The fact is stored in SQLite under that selected `user_id`.
4. On later turns or a new conversation, the graph retrieves that profile's saved facts and injects them as contextual memory for the model.
5. Type `Forget concise troubleshooting steps` to remove matching memories, or use the sidebar button to clear all memories for the profile.

Memory is explicit and user-controlled; the application does not silently infer and store personal facts. It rejects obvious password/secret/API-key content. This filter is only a basic demo safeguard, not a complete sensitive-data detector.

## Demo user roles and admin dashboard

The project intentionally uses a role selector instead of real authentication because it is a university demonstration. Employee records are imported from the root-level `employees.csv` file. Required columns are `employee_id`, `name`, `department` and `email_id`. The last five rows in the CSV are assigned `it_admin`; all preceding rows are assigned `employee`. Keep the CSV order unchanged if you want to retain that rule.

Regular employees can create tickets, view their own tickets, request escalation after the four-hour threshold, and request closure after a ticket is Resolved. IT Admins can view all tickets and update status using the separate `ticket_update` LangGraph tool or the IT Admin Dashboard. The backend rejects a Closed status until the employee has requested closure. Status changes and closure requests are recorded in `ticket_status_history`.

The sidebar provides separate Employee and IT Admin dropdowns plus an active demo profile selector. It simulates choosing an identity and is not authentication. This is suitable for a controlled university demonstration, not for deployment with real employee data or on an untrusted network. The status-update function still checks the selected employee's database role before writing a change.

When updating the employee list, edit `employees.csv` and restart the application. The import is run at startup and updates employee details and role assignments without deleting ticket or memory records. The last five rows remain the administrator group.

## RAG modules
- `rag/document_loader.py`: reads Markdown knowledge articles.
- `rag/chunking.py`: creates overlapping text chunks.
- `rag/embeddings.py`: calls OpenAI `text-embedding-3-small`.
- `rag/vector_store.py`: normalizes and persists vectors in FAISS.
- `rag/bm25_retriever.py`: keyword retrieval.
- `rag/hybrid_retriever.py`: combines FAISS and BM25 ranks using Reciprocal Rank Fusion.
- `rag/service.py`: lazy singleton and index refresh.

Re-run `python build_index.py` after changing knowledge articles or embedding model/dimensions. Embedding calls incur API usage charges.

## Memory vs checkpoint vs UI state
- Streamlit session state: chat display and current browser session.
- LangGraph SQLite checkpointer: workflow messages/state for a conversation `thread_id` across app restarts.
- Long-term user memory: reusable explicit facts stored by `user_id`, shared across that user's separate conversation threads.

## Tests
```powershell
pytest -q
```
Syntax compilation can be checked with:
```powershell
python -m compileall -q .
```

## Demo prompts
- `How do I reset my VPN password?`
- `Show my tickets.`
- `Remember that I prefer concise troubleshooting steps.`
- `What communication style do I prefer?`
- `Forget concise troubleshooting steps.`
- `My VPN is failing. Please prepare a ticket for me.` (review preview, then answer yes/no)
- `What is the status of INC123456AB?`
- As an employee, `Please close ticket INC123456AB` (only after it is Resolved).
- As an IT Admin, `Update ticket INC123456AB to Resolved with note: VPN profile repaired.`
- As an IT Admin, `Close ticket INC123456AB` (only after the employee requested closure).

This is an educational prototype. Validate API access, package compatibility and end-to-end tool execution in your own environment before presentation.


## Ticket escalation policy

The `ticket_escalation` tool permits user-requested escalation only when at least four hours have elapsed since the ticket's UTC `created_at` timestamp. Before that point, it returns the remaining wait time. It verifies that the ticket belongs to the current employee, rejects resolved/closed/cancelled tickets, and prevents duplicate escalation. Successful escalation updates the existing ticket's status to `Escalated` and records `escalated_at` and `escalation_note`.

Existing SQLite databases are migrated automatically by `init_db()` to add the escalation columns. No new ticket is created during escalation.
