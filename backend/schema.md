# Trace Database Schema (PostgreSQL)

Structural trace payload captured by the backend pipeline for every agent interaction.

## Database Table Structure (`traces`)

| Column Name | Data Type | Description |
| :--- | :--- | :--- |
| `id` | `SERIAL` (INT) | Primary key, auto-incremented index. |
| `trace_id` | `VARCHAR(255)` | Unique UUID string tracking the specific chat session. |
| `version` | `VARCHAR(50)` | Version tag of the agent logic being run (e.g., 'v1.0'). |
| `user_prompt` | `TEXT` | The exact string raw input sent by the human user. |
| `final_response` | `TEXT` | The final conversational string returned by the agent. |
| `messages_dump` | `JSONB` | Native PostgreSQL JSON array storing the complete step-by-step history from LangGraph (`HumanMessage`, `ToolMessage`, `AIMessage`). |
| `latency_seconds` | `NUMERIC(6,3)` | The mathematical decimal runtime execution speed of the graph run. |
| `created_at` | `TIMESTAMP` | Automatic timestamp generated at the time of insertion. |