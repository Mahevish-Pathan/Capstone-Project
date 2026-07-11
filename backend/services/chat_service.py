import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()


class ChatService:

    def __init__(self):

        self.client = Groq(
            api_key=os.getenv("GROQ_API_KEY")
        )

    def generate_answer(
        self,
        query=None,
        context=None,
        prompt=None,
        system_prompt=None
    ):

        # ---------------------------------------
        # Evaluation Mode
        # ---------------------------------------

        if prompt is not None:

            messages = []

            if system_prompt:

                messages.append(
                    {
                        "role": "system",
                        "content": system_prompt
                    }
                )

            messages.append(
                {
                    "role": "user",
                    "content": prompt
                }
            )

        # ---------------------------------------
        # Normal RAG Mode
        # ---------------------------------------

        else:

            final_prompt = f"""
You are MediAssist, a helpful hospital assistant.

Use only the provided context to answer the question.

If the context contains relevant information, give the best complete answer
supported by that context. Do not start with "I don't know" just because the
context may not contain every possible detail.

If the context is empty or does not contain relevant information, say:
"I don't know based on the available hospital documents."

When useful, mention the source filename and page shown in the context.

Context:

{context}

Question:

{query}

Answer:
"""

            messages = [
                {
                    "role": "user",
                    "content": final_prompt
                }
            ]

        response = self.client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0
        )

        return response.choices[0].message.content
