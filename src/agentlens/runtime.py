from collections.abc import Callable
from typing import Any
from agentlens.tools.registry import ToolRegistry

def run(model: Callable, registry: ToolRegistry , max_steps: int =5):
    results = []
    for steps in range(max_steps):
        response = model(results)
        if "final" in response:
            return response["final"]
        tool_name = response["name"]
        tool_arguments = response["arguments"]
        tool_result = registry.execute(tool_name, tool_arguments)
        results.append(tool_result)

    raise RuntimeError("Maximum steps exceeded")