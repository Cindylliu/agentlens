from collections.abc import Callable
from typing import Any

from agentlens.tools.registry import ToolRegistry
from agentlens.event_recorder import EventRecorder
from agentlens.task import Task, TaskStatus

def run(
    model: Callable,
    registry: ToolRegistry,
    max_steps: int = 5,
    recorder: EventRecorder | None = None,
    task: Task | None = None) -> Any:
    """Coordinate an agent's execution through a bounded execution loop.

    Repeatedly invoke the model with the accumulated tool execution
    results. Process each model response by either executing a
    requested tool through the tool registry or returning the
    model's final answer.

    Store successful tool results in an in-memory list and pass
    them to the model during subsequent iterations.

    Optionally record execution events to support monitoring,
    debugging and traceability.

    Execution terminates when the model provides a final answer,
    an exception interrupts execution, or the maximum number of
    model iterations is reached.

    Args:
        model: A callable that accepts a list of previous tool
            results and returns a dictionary containing either
            a tool request or a final answer.
        registry: A ToolRegistry instance responsible for locating,
            validating and executing registered tools.
        max_steps: The maximum number of model invocations permitted
            during a single execution. Defaults to 5.
        recorder: An optional EventRecorder instance used to record
            execution events. Defaults to None.

    Returns:
        The value associated with the "final" key in the model's
        response. The return type depends on the model implementation.

    Raises:
        RuntimeError: If the maximum number of steps is reached
            without receiving a final answer.
        KeyError: If a requested tool is not registered or a tool
            request is missing a required dictionary key.
        TypeError: If the provided tool arguments have an invalid
            structure or are incompatible with the tool signature.

    Notes:
        Exceptions raised by the model or registered tools are
        propagated to the caller.

        Exceptions raised during registry execution are recorded
        as TOOL_FAILED events when a recorder is provided.

        The execution history is maintained in memory for the
        duration of the run.

    Examples:
        A model may request a tool using the following response:

            {
                "name": "read_invoice",
                "arguments": {"invoice_id": "INV-001"}
            }

        Alternatively, it may complete the execution by returning:

            {"final": 300}
    """
    task_id = task.id if task is not None else None
    if task is not None:
        task.start()

    try: 
        results = []
        for steps in range(max_steps):
            if recorder is not None:
                recorder.record("MODEL_REQUESTED", task_id=task_id)
            response = model(results)
            if "final" in response:
                if task is not None:
                    task.complete()
                if recorder is not None:
                    recorder.record("TASK_COMPLETED", task_id=task_id)
                return response["final"]
            tool_name = response["name"]
            if recorder is not None: 
                recorder.record("TOOL_STARTED", tool_name, task_id=task_id)
            tool_arguments = response["arguments"]
            try:
                tool_result = registry.execute(tool_name, tool_arguments)
            except Exception:
                if recorder is not None:
                    recorder.record("TOOL_FAILED", tool_name, task_id=task_id)
                raise 
            if recorder is not None:
                recorder.record("TOOL_COMPLETED", tool_name, task_id=task_id)
            results.append(tool_result)
        if recorder is not None:
            recorder.record("STEP_LIMIT_EXCEEDED", task_id=task_id)
        raise RuntimeError("Maximum steps exceeded")
        
    except Exception:
        if task is not None and task.status == TaskStatus.RUNNING:
            task.fail()
        raise
    