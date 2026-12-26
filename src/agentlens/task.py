import uuid
from datetime import datetime, timezone
from enum import Enum 

class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class Task:
    TRANSITION = {
                TaskStatus.PENDING: {TaskStatus.RUNNING},
    
                TaskStatus.RUNNING: {
                    TaskStatus.COMPLETED,
                    TaskStatus.FAILED
                },
    
                TaskStatus.COMPLETED: set(),
                TaskStatus.FAILED: set()
            }
    def __init__(self, agent_id: uuid.UUID, description:str):
        self.id = uuid.uuid4()
        self.created_at = datetime.now(timezone.utc)
        self.agent_id = agent_id
        self.description = description
        self._status = TaskStatus.PENDING

    @property 
    def status(self):
        return self._status

    def _transition(
        self,
        new_status: TaskStatus
    ) -> None:

        allowed = Task.TRANSITION[self._status]

        if not allowed:
            raise ValueError(f"{self._status.value} cannot transition to any other status")
        
        if new_status not in allowed:
            raise ValueError(
                f"Cannot transition from {self._status.value} "
                f"to {new_status.value}"
            )

        self._status = new_status

    def start(self) -> None:
        self._transition(TaskStatus.RUNNING)

    def complete(self) -> None:
        self._transition(TaskStatus.COMPLETED)

    def fail(self) -> None:
        self._transition(TaskStatus.FAILED)


