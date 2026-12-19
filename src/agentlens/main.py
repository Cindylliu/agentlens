from agentlens.gemini_client import GeminiClient
from agentlens.gemini_adapter import GeminiAdapter
from agentlens.event_recorder import EventRecorder
from agentlens.tools.registry import ToolRegistry
from agentlens.runtime import run

def main() -> None:

    # 1. Initialise the real Gemini client
    client = GeminiClient()

    # 2. Define your prompt
    prompt = "Explain what an AI agent is in two sentences."

    # 3. Create the adapter
    adapter = GeminiAdapter(client, prompt)

    # 4. Create the registry
    registry = ToolRegistry()

    # 5. Create the event recorder
    recorder = EventRecorder()

    # 6. Execute the runtime
    result = run(adapter, registry, max_steps=5, recorder=recorder)

    # 7. Display the AI response
    print("Gemini response:")
    print(result)

    # 8. Display execution history
    print("\nExecution history:")

    for event in recorder.get_events():
        print(event["timestamp"], event["event_type"])


if __name__ == "__main__":
    main()