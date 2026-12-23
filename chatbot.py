
import requests
import logging

from src.retriever import Retriever

logger = logging.getLogger(__name__)

class CollegeChatbot:

    def __init__(self):
        self.api_url = "http://localhost:11434/api/chat"
        self.model = "llama3.2"
        self.retriever = Retriever()

    def generate_answer(self, question, context=""):
        response = requests.post(
            self.api_url,
            json={
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": "Answer using only the supplied college information. Do not invent information."
                    },
                    {
                        "role": "user",
                        "content": f"College Information:\n{context}\n\nQuestion: {question}"
                    }
                ],
                "stream": False,
                "options": {
                    "num_predict": 450,
                    "num_ctx": 2048
                }
            },
            timeout=300
        )

        response.raise_for_status()
        return response.json()["message"]["content"]

    def get_answer(self, question):
        results = self.retriever.retrieve(question, k=4)

        if not results:
            return "Sorry, I could not find relevant information."

        context = "\n\n".join(
            item["text"][:700]
            for item in results
        )

        answer = self.generate_answer(question, context)
        return answer.strip()