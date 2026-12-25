from agentlens.gemini_client import GeminiClient
from agentlens.gemini_adapter import GeminiAdapter
from agentlens.event_recorder import EventRecorder
from agentlens.tools.registry import ToolRegistry
from agentlens.tools.schema import ToolSchema

from agentlens.runtime import run
from agentlens.tools.invoice import read_invoice
from agentlens.tools.invoice import find_purchase_order

def main() -> None:

    # 1. Initialise Gemini client
    client = GeminiClient()

    # 2. Create ToolRegistry
    registry = ToolRegistry()

    # 3. Register read_invoice
    registry.register("read_invoice", read_invoice)

    # 4. Register find_purchase_order
    registry.register("find_purchase_order", find_purchase_order)

    # 5. Define the prompt
    prompt = """
        Review invoice INV-001.
    
        Use the available tools to retrieve the invoice
        and its corresponding purchase order.
    
        Compare their amounts and explain any discrepancy.
        Do not invent missing information.
        """
        
    tool_schemas = registry.list_tool_schemas()
    # 6. Create GeminiAdapter with registered tool schemas
    adapter = GeminiAdapter(client, prompt, tool_schemas)

    # 7. Create EventRecorder
    recorder = EventRecorder()

    # 8. Execute run()
    result = run(adapter, registry, max_steps=5, recorder=recorder)

    # 9. Display the final answer and execution history
    print("Gemini response:")
    print(result)

    print("\nExecution history:")

    for event in recorder.get_events():
        print(
            event["timestamp"],
            event["event_type"],
            event["tool_name"] or ""
        )


if __name__ == "__main__":
    main()