# AI Reliability Copilot - Project Directory Layout

This document provides a comprehensive structural blueprint of the repository layout. It maps out how the different modules intersect, where essential configuration states reside, and how the multi-team architecture is distributed across the workspace.

---

##  Repository Architecture Map

```text
AI-Reliability-Copilot/
├── README.md                           # Main project documentation and setup instructions
├── requirements.txt                    # Python project dependencies across all engine blocks
│
├── agent/                              # --- MEMBER 1: AGENT CORE PIPELINE ---
│   ├── .env                            # API keys and environment variables (Chroma paths, Groq keys)
│   ├── agent.py                        # Live running agent loop
│   ├── mock_data.py                    # Mock runner files for trace generation validation
│   └── chroma_db/                      # Local vector database storage copies for the agent
│       └── chroma.sqlite3
│
├── backend/                            # --- BACKEND SERVER & CORE INTEGRATION ENGINE ---
│   ├── main.py                         # FastAPI operational endpoint server
│   ├── db.py                           # Database connectivity pool utility helper
│   ├── check_db.py                     # Debug tool to inspect trace records inside PostgreSQL
│   ├── schema.md                       # Structured schema models documentation
│   └── chroma_db/                      # Local isolated Chroma environment copies for server testing
│       └── chroma.sqlite3
│
├── chroma_db/                          # --- CENTRAL PRODUCTION VECTOR STORE INDEX ---
│   ├── chroma.sqlite3                  # Persistent SQLite instance database map
│   └── 7cf1ccf8-e1fc-4c51-b...        # Vector indexing collections space used by Member 3's engine
│
├── evaluation-engine/                  # --- MEMBER 2: HEURISTIC PATTERN EVALUATION ENGINE ---
│   ├── README.md                       # Evaluation suite internal handbook
│   ├── requirements.txt                # Specific sub-module requirements
│   ├── show_report.py                  # CLI reporting evaluation dashboard compiler
│   ├── test_api_call.py                # Standalone endpoint ping test suite
│   ├── api_and_tests/                  # Automated verification tests for processing pipelines
│   │   ├── main.py                     # Local parsing workspace engine
│   │   └── test_[...].py               # Step matrix validation suites (parser, matcher, classifier)
│   ├── classifier/                     # Severity Scoring Matrix Systems
│   │   ├── classifier.py               # Evaluates risk profiles against tracked findings arrays
│   │   ├── hard_gates.py               # Rules engine enforcing deployment blocks
│   │   ├── report_builder.py           # Compiles structural payloads into the base metrics dict
│   │   └── weighted_scoring.py         # Advanced multi-variable pattern tracking weights
│   ├── config/                         # Rule-set criteria weights and parameter properties
│   │   ├── task_category_weights.json
│   │   └── thresholds.json
│   ├── mock_trace/                     # Log traces used for offline simulation testing
│   │   └── real_traces.json
│   ├── parser/                         # Raw execution logs conversion layer
│   │   └── trace_parser.py             # Matches raw transaction data to core schema profiles
│   └── patterns/                       # Failure profiling check functions
│       ├── pattern_definitions.py      # Standard error signature string maps
│       └── pattern_matcher.py          # Scans chronological step arrays for regressions
│
├── frontend/                           # --- MEMBER 5: WEB DASHBOARD INTERFACE UI ---
│   └── README.md                       # React implementation guidelines, assets, components
│
├── src/                                # --- MEMBER 3: GROUNDED EXPLANATION RAG PIPELINE ---
│   └── rag/
│       ├── chunker.py                  # Parses context articles into structural knowledge tokens
│       ├── embeddings.py               # Connects data profiles to the active vectorization text model
│       ├── explanation_generator.py    # Interfaces with Groq to construct natural narrative summaries
│       ├── explanation_retriever.py    # Query translator feeding target variables into ChromaDB
│       ├── build_vector_db.py          # System initialization helper for standard documentation indices
│       ├── build_explanation_db.py     # Populates explanation nodes inside target database tables
│       ├── test_[...].py               # Component suite verifying retrieval and generation accuracy
│       ├── data/                       # Grounding reference documents (Company guidelines)
│       │   ├── faq.txt
│       │   ├── product_catalog.txt
│       │   ├── refund_policy.txt
│       │   ├── return_policy.txt
│       │   └── shipping_policy.txt
│       └── evaluation_data/            # Regression pattern context definitions
│           ├── completion_collapse.txt
│           ├── high_risk_regression.txt
│           ├── latency_increase.txt
│           ├── tool_call_failed.txt
│           └── tool_switch_due_to_ambiguity.txt
