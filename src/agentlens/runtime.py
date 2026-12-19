from collections.abc import Callable
from typing import Any

from agentlens.tools.registry import ToolRegistry
from agentlens.event_recorder import EventRecorder

def run(
    model: Callable,
    registry: ToolRegistry,
    max_steps: int = 5,
    recorder: EventRecorder | None = None
) -> Any:
    results = []
    for steps in range(max_steps):
        if recorder is not None:
            recorder.record("MODEL_REQUESTED")
        response = model(results)
        if "final" in response:
            if recorder is not None:
                recorder.record("TASK_COMPLETED")
            return response["final"]
        tool_name = response["name"]
        if recorder is not None: 
            recorder.record("TOOL_STARTED", tool_name)
        tool_arguments = response["arguments"]
        try:
            tool_result = registry.execute(tool_name, tool_arguments)
        except Exception:
            if recorder is not None:
                recorder.record("TOOL_FAILED", tool_name)
            raise 
        if recorder is not None:
            recorder.record("TOOL_COMPLETED", tool_name)
        results.append(tool_result)
        
    if recorder is not None:
        recorder.record("STEP_LIMIT_EXCEEDED")
    raise RuntimeError("Maximum steps exceeded")