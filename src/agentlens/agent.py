"""Agent registration and lifecycle."""
import uuid
from datetime import datetime, timezone
from enum import Enum
import warnings
class AgentStatus(Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    ARCHIVED = "archived"
    
class Agent:
    agents_by_id: dict[uuid.UUID, "Agent"] = {}
    def __init__(self, name:str, description:str, version:str, status: AgentStatus=AgentStatus.DRAFT):
        self.id = uuid.uuid4()
        self.name = name
        self.description = description
        self.version = version 
        if not isinstance(status, AgentStatus):
            raise TypeError("status must be an AgentStatus")
        self._status = status
        self._status = status
        if not isinstance(self._status, AgentStatus):
            raise TypeError("wrong assignment to Agent status")
        self.created_at = datetime.now(timezone.utc)
        Agent.agents_by_id[self.id] = self

    @property
    def status(self):
        return self._status

    def archive(self) -> None:
        if self._status == AgentStatus.ARCHIVED:
            warnings.warn(f"the agent {self.id} is already archived")
        self._status = AgentStatus.ARCHIVED

    def activate(self) -> None:
        if self._status == AgentStatus.DRAFT:
            self._status = AgentStatus.ACTIVE



        





