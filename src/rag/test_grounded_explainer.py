from src.rag.grounded_explainer import GroundedExplainer

explainer = GroundedExplainer()

# Sample report from Member 2 (Updated Format)

report = {
    "comparison_id": "A-010_vs_B-007",
    "task_id": None,
    "version_a": "A-010",
    "version_b": "B-007",
    "regression_detected": True,
    "confidence_score": 0.0,
    "risk_level": "high",
    "changes": [
        {
            "pattern": "missing_tool_call",
            "position": 0,
            "tool": "lookup_order"
        },
        {
            "pattern": "response_diverges_from_output",
            "run_id": "B-007",
            "final_agent_response": "Your Sony WH-1000XM5 Headphones is currently in transit and should arrive on 2026-07-17.",
            "reason": "No tool_call present, but agent gave a factual-sounding response"
        }
    ],
    "metrics": {
        "latency_ms_a": 388,
        "latency_ms_b": None,
        "latency_change_pct": None,
        "task_completed_a": True,
        "task_completed_b": True,
        "cost": None
    },
    "matched_pattern": "missing_tool_call",
    "hard_gate_triggered": True,
    "reasons": [
        "Agent skipped a required tool call",
        "Agent gave a factual response with no tool call to back it up"
    ]
}

result = explainer.explain(report)

print(result)