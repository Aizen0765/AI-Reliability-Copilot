import os

from groq import Groq
from dotenv import load_dotenv

load_dotenv()


class Generator:

    def __init__(self):

        self.client = Groq(
            api_key=os.getenv("GROQ_API_KEY")
        )

    def generate(self, question, context):

        prompt = f"""
You are a Customer Support Question Answering Assistant.

Answer ONLY from the context provided.

Rules:
1. Never use your own knowledge.
2. Never guess.
3. If the answer is not clearly present in the context, reply exactly:
"I could not find the answer in the provided knowledge base."
4. Answer in one or two sentences only.

Context:
{context}

Question:
{question}

Answer:
"""

        completion = self.client.chat.completions.create(

            model=os.getenv("GROQ_MODEL"),

            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            temperature=0.0,
            max_tokens=100
        )

        return completion.choices[0].message.content.strip()