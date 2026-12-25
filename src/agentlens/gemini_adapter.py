from agentlens.gemini_client import GeminiClient
import json


class GeminiAdapter:
    """Adapt the Gemini client to the AgentLens runtime interface.

    Translate generic AgentLens tool schemas into Gemini-compatible
    function declarations and forward generation requests to the
    Gemini client.

    Implement the callable interface expected by the runtime and
    convert generated text into a runtime-compatible response
    dictionary.

    The Gemini client and tool schemas are supplied externally
    through dependency injection.

    Attributes:
        geminiClient: The Gemini client responsible for communicating
            with the external Gemini API.
        prompt: The instruction or user request sent to Gemini.
        tool_schemas: A list of generic tool schemas describing
            the tools available to the model.
    """
    def __init__(
        self,
        client: GeminiClient,
        prompt: str,
        tool_schemas: list[dict] | None = None
    ) -> None:
        """Initialise the adapter with its dependencies.

        Store the supplied Gemini client, prompt and tool schemas.
        Create an independent empty list if no tool schemas are
        provided.

        Args:
            client: An initialised GeminiClient instance used to
                submit generation requests.
            prompt: The instruction or user request to process.
            tool_schemas: An optional list of tool schemas generated
                by the tool registry. Defaults to an empty list
                when omitted.
        """
    
        # Store the dependencies
        self.geminiClient = client
        self.prompt = prompt
        if tool_schemas is None:
            tool_schemas = []
        self.tool_schemas = tool_schemas
        self._previous_interaction_id = None
        self._pending_call_id = None 
        self._pending_tool_name = None

    def _format_tools(self) -> list[dict]:
        """Convert generic tool schemas into Gemini function declarations.

        Create a new dictionary for each tool schema and include
        the function declaration type required by Gemini.

        Preserve the original top-level schema dictionaries by
        using dictionary unpacking.

        Returns:
            A list of Gemini-compatible function declarations.
            Returns an empty list if no tool schemas are available.
        """
        tools = []

        for schema in self.tool_schemas:
            # Convert into Gemini's format
            gemini_tool = {
                "type" : "function",
                **schema
            }
            # Append the converted declaration
            tools.append(gemini_tool)

        return tools

    def __call__(self, results: list[dict]) -> dict:
        """Generate a Gemini response through the runtime interface.

        Format the available tool schemas and submit the stored
        prompt to the Gemini client. Include tool declarations
        only when tools are available.

        Wrap the generated output in a dictionary compatible with
        the AgentLens runtime's final response format.

        Args:
            results: A list of previous tool execution results
                supplied by the runtime. Accepted for interface
                compatibility but currently unused.

        Returns:
            A dictionary containing the generated output under
            the "final" key.

        Notes:
            Exceptions raised by the Gemini client are propagated
            to the caller.

            The current implementation treats every successful
            client response as a final answer.
        """
        # Generate a response using the client
        # Return the response in runtime-compatible format
        tools = self._format_tools()

        if results:
            latest_result = results[-1]

            formatted_result = self._format_tool_result(latest_result)

            response = self.geminiClient.generate(
                [formatted_result],
                tools = tools,
                previous_interaction_id = self._previous_interaction_id
            )
        elif tools:
            response = self.geminiClient.generate(
                self.prompt,
                tools = tools
            )

        else: 
            response = self.geminiClient.generate(self.prompt)

        return self._parse_response(response)

    def _parse_response(self, response) -> dict:
        for step in response.steps or []:
            if step.type == "function_call":
                # Return the tool request dictionary
                name = step.name
                arguments = step.arguments
                self._previous_interaction_id = response.id
                self._pending_call_id = step.id
                self._pending_tool_name = step.name
                return {"name":name, "arguments":arguments}
            
        result = response.output_text

        return {"final":result}

    def _format_tool_result(self, result: dict) -> dict:
        return {
            "type": "function_result",
            "name": self._pending_tool_name,
            "call_id": self._pending_call_id ,
            "result": [
                {
                    "type": "text",
                    "text": json.dumps(result)
                }
            ]
        }
