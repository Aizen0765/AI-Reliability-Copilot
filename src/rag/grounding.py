class GroundedExplanation:

    def explain(self, result):

        explanation = {
            "question": result["question"],
            "answer": result["answer"],
            "sources": [],
            "retrieved_context": result["context"],
            "confidence": ""
        }

        # Store source names
        for source in result["sources"]:
            explanation["sources"].append(source["source"])

        # Simple confidence score
        if len(explanation["sources"]) >= 2:
            explanation["confidence"] = "High"
        elif len(explanation["sources"]) == 1:
            explanation["confidence"] = "Medium"
        else:
            explanation["confidence"] = "Low"

        return explanation