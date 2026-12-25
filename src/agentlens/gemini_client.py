import os

from dotenv import load_dotenv
from google import genai


class GeminiClient:
    """Manage communication between AgentLens and the Gemini API.

    Load and validate the required environment configuration,
    initialise the Google Gemini SDK client and submit generation
    requests using the configured model.

    Support both standard text generation and requests containing
    optional tool declarations.

    Attributes:
        model: The Gemini model name retrieved from the environment.
        client: The initialised Google Gemini SDK client.
    """
    def __init__(self):
        """Initialise the Gemini client using environment variables.

        Load environment variables from the local .env file when
        available, retrieve the API key and model name, and initialise
        the Google Gemini SDK client.

        Required environment variables:
            GEMINI_API_KEY: API key used to authenticate requests.
            GEMINI_MODEL: Name of the Gemini model to use.

        Raises:
            ValueError: If the API key is missing or blank, or the
                model name is missing or empty.
        """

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

    def generate(
            self,
            prompt: str | list[dict],
            *,
            tools: list[dict] | None = None,
            previous_interaction_id: str | None = None
        ):
        """Send a generation request to the Gemini API.

        Submit the provided prompt to the configured Gemini model.
        Include tool declarations when a non-empty collection of
        tools is supplied.

        The request uses a timeout of 60 seconds.

        Args:
            prompt: The input text or instruction sent to Gemini.
            tools: An optional list of Gemini-compatible tool
                declarations describing the available functions,
                their parameters and usage. Must be provided as
                a keyword argument.

        Returns:
            The output_text attribute of the Gemini API response.

        Notes:
            Exceptions raised by the Gemini SDK are propagated
            to the caller.

            This method currently extracts the Gemini sdk response
        """
        request = {
            "model" : self.model,
            "input" : prompt,
            "timeout" : 60.0
        }

        if tools: 
            request["tools"] = tools

        if previous_interaction_id: 
            request["previous_interaction_id"] = previous_interaction_id

        return self.client.interactions.create(**request)