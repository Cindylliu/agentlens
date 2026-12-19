import os

from dotenv import load_dotenv
from google import genai


class GeminiClient:

    def __init__(self):
        # Load environment variables
        load_dotenv()

        # Retrieve API key
        api_key = (os.getenv("GEMINI_API_KEY") or "").strip()
        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing")

        # Retrieve model name
        self.model = os.getenv("GEMINI_MODEL")
        if not self.model:
            raise ValueError("GEMINI_MODEL is missing")

        # Initialise Gemini client
        self.client = genai.Client(api_key=api_key)

    def generate(self, prompt: str) -> str:
        # Send request to Gemini
        response = self.client.interactions.create(
            model = self.model, 
            input = prompt,
            timeout = 60.0
        )

        # Return generated text
        return response.output_text