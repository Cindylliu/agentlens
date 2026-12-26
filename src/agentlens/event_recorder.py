from datetime import datetime, timezone
from uuid import UUID


class EventRecorder:
    """Record and retrieve agent execution events.

    Maintain an in-memory history of events generated during agent
    execution, including model requests, tool executions, failures
    and task completion.

    Each event contains an event type, an optional tool name and
    a UTC timestamp formatted according to ISO 8601.

    Events are stored in the order in which they are recorded,
    supporting execution monitoring, debugging and traceability.

    Attributes:
        _events: An instance-level list containing recorded
            execution event dictionaries.
    """
    def __init__(self) -> None:
        """Initialise an event recorder with an empty event history."""
        self._events = []

    def record(
        self,
        event_type: str,
        tool_name: str | None = None,
        *, 
        task_id: UUID | None = None
    ) -> None:
        """Record an execution event with its UTC timestamp.

        Create an event dictionary containing the event type,
        optional tool name and current UTC timestamp, then append
        it to the internal event history.

        Args:
            event_type: A string identifying the execution event,
                such as MODEL_REQUESTED, TOOL_STARTED,
                TOOL_COMPLETED or TOOL_FAILED.
            tool_name: The name of the tool associated with the
                event. Defaults to None for events that are not
                associated with a specific tool.
        """
        event = {
            "event_type": event_type,
            "tool_name": tool_name,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        if task_id is not None:
            event["task_id"] = str(task_id) 
        self._events.append(event)
    
    def get_events(self) -> list[dict]:
        return [event.copy() for event in self._events]