from agentlens.gemini_client import GeminiClient


class GeminiAdapter:

    def __init__(
        self,
        client: GeminiClient,
        prompt: str
    ) -> None:
        # Store the client
        # Store the prompt
        self.geminiClient = client
        self.prompt = prompt

    def __call__(self, results: list[dict]) -> dict:
        # Generate a response using the client
        # Return the response in runtime-compatible format
        result = self.geminiClient.generate(self.prompt)
        return {"final": result} 
