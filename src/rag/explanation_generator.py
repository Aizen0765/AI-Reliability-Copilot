import os

from groq import Groq
from dotenv import load_dotenv


load_dotenv()


class Generator:

    def __init__(self):

        self.client = Groq(
            api_key=os.getenv("GROQ_API_KEY")
        )

    def generate(self, evaluation_report, retrieved_pattern):

        prompt = f"""
You are an AI Reliability Explanation Assistant.

Your task is to explain the evaluation results ONLY using the retrieved knowledge below.

Never invent reasons.
Never add assumptions.
Only explain the verified evidence.

Evaluation Report:

{evaluation_report}

Retrieved Knowledge:

{retrieved_pattern}

Write:

1. Summary
2. Root Cause
3. Business Impact
4. Recommended Action

Keep the explanation concise and professional.
"""

        completion = self.client.chat.completions.create(

            model=os.getenv("GROQ_MODEL"),

            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            temperature=0.2,
            max_tokens=350
        )

        return completion.choices[0].message.content