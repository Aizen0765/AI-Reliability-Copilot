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
You are a Question Answering Assistant.

Answer ONLY using the context below.

If the answer is not present in the context, say:
"I could not find the answer in the provided knowledge base."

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
            max_tokens=120
        )

        return completion.choices[0].message.content.strip()