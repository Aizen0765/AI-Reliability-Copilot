import json

from src.rag.explanation_retriever import ExplanationRetriever
from src.rag.generator import Generator


class GroundedExplainer:

    def __init__(self):

        self.retriever = ExplanationRetriever()
        self.generator = Generator()

    def explain(self, evaluation_report):

        if isinstance(evaluation_report, str):
            evaluation_report = json.loads(evaluation_report)

        pattern = evaluation_report.get("matched_pattern")

        # No regression case
        if pattern is None:

            return f"""
============================================================
AI Reliability Grounded Explanation
============================================================

Comparison ID : {evaluation_report['comparison_id']}

Task : {evaluation_report['task_id']}

Compared Versions :
{evaluation_report['version_a']}  →  {evaluation_report['version_b']}

Regression Status : NOT DETECTED

Risk Level : {evaluation_report['risk_level'].upper()}

Confidence Score : {evaluation_report['confidence_score']*100:.0f}%

------------------------------------------------------------

Summary

No regression pattern was detected.

The newer AI agent behaves consistently with the previous version.

Deployment Recommendation

✅ SAFE TO DEPLOY

============================================================
"""

        # Retrieve matching explanation pattern
        results = self.retriever.search(pattern, top_k=1)

        retrieved_pattern = results["documents"][0][0]

        # Generate explanation using Groq
        llm_explanation = self.generator.generate(
            evaluation_report,
            retrieved_pattern
        )

        metrics = evaluation_report["metrics"]

        response = f"""
============================================================
AI Reliability Grounded Explanation
============================================================

Comparison ID : {evaluation_report['comparison_id']}

Task : {evaluation_report['task_id']}

Compared Versions :
{evaluation_report['version_a']}  →  {evaluation_report['version_b']}

Regression Status : DETECTED

Risk Level : {evaluation_report['risk_level'].upper()}

Confidence Score : {evaluation_report['confidence_score']*100:.0f}%

------------------------------------------------------------

Performance Summary

Latency (Version A)      : {metrics.get('latency_ms_a')}

Latency (Version B)      : {metrics.get('latency_ms_b')}

Latency Change (%)       : {metrics.get('latency_change_pct')}

Task Completed (A)       : {metrics.get('task_completed_a')}

Task Completed (B)       : {metrics.get('task_completed_b')}

Cost                     : {metrics.get('cost')}

------------------------------------------------------------

Matched Pattern

{pattern}

------------------------------------------------------------

Reasons

"""

        for reason in evaluation_report["reasons"]:
            response += f"- {reason}\n"

        response += f"""

------------------------------------------------------------

Grounded Knowledge Retrieved

{retrieved_pattern}

------------------------------------------------------------

LLM Generated Explanation

{llm_explanation}

------------------------------------------------------------

Deployment Recommendation
"""

        if evaluation_report["hard_gate_triggered"]:

            response += """

🚫 BLOCK DEPLOYMENT

The evaluation engine triggered a hard gate.

Deployment should be blocked until the regression is resolved.
"""

        else:

            response += """

✅ REVIEW BEFORE DEPLOYMENT

Review this regression before approving deployment.
"""

        response += "\n============================================================"

        return response