from src.rag.grounded_explainer import GroundedExplainer

explainer = GroundedExplainer()

# Sample report from Member 2
report = {
    "comparison_id": "cmp_0044",
    "task_id": "book_hotel_goa",
    "version_a": "v1.1",
    "version_b": "v1.2",
    "regression_detected": True,
    "confidence_score": 0.82,
    "risk_level": "medium",
    "changes": [
        {
            "step_index": 2,
            "type": "tool_replaced",
            "from": "customer_db",
            "to": "web_search"
        }
    ],
    "metrics": {
        "latency_delta_pct": 42,
        "cost_delta_pct": 18,
        "task_completion_delta_pct": -11
    },
    "matched_pattern": "tool_switch_due_to_ambiguity",
    "hard_gate_triggered": False,
    "reasons": [
        "task_completion_drop_beyond_threshold",
        "tool_sequence_diverged_at_step_2"
    ]
}

result = explainer.explain(report)

print(result)