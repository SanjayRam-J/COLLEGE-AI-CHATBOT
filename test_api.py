import os
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()

api_key = os.getenv("ANTHROPIC_API_KEY")

if not api_key:
    print("ERROR: API key not found")
else:
    try:
        client = Anthropic(api_key=api_key)

        client.models.list()

        print("SUCCESS: Anthropic API authentication working!")

    except Exception as e:
        print("API ERROR:", type(e).__name__)
        print("Details:", str(e))
