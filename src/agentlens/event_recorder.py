from datetime import datetime, timezone


class EventRecorder:

    def __init__(self) -> None:
        self._events = []

    def record(
        self,
        event_type: str,
        tool_name: str | None = None
    ) -> None:
        event = {
            "event_type": event_type,
            "tool_name": tool_name,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        self._events.append(event)

    def get_events(self) -> list[dict]:
        return [event.copy() for event in self._events]