"""Agent registration and lifecycle."""
import uuid
from datetime import datetime, timezone
from enum import Enum
import warnings
class AgentStatus(Enum):
    """Define the possible lifecycle states of an agent.

    Attributes:
        DRAFT: The agent has been created but has not been activated.
        ACTIVE: The agent has been activated.
        ARCHIVED: The agent has been retired from active use.
    """
    DRAFT = "draft"
    ACTIVE = "active"
    ARCHIVED = "archived"
    
class Agent:
    """Represent an AI agent and manage its lifecycle.

    Each agent has a unique identifier, descriptive metadata,
    a creation timestamp and a lifecycle status.

    Newly created agents are automatically registered in an
    in-memory dictionary using their unique identifiers.

    Attributes:
        agents_by_id: A class-level dictionary mapping unique agent
            identifiers to their corresponding Agent instances.
        id: A unique UUID assigned to the agent.
        name: The human-readable name of the agent.
        description: A description of the agent's responsibilities.
        version: The version identifier of the agent.
        created_at: The UTC timestamp indicating when the agent
            was created.
        status: The current lifecycle status of the agent.
    """
    agents_by_id: dict[uuid.UUID, "Agent"] = {}
    def __init__(self, name:str, description:str, version:str, status: AgentStatus=AgentStatus.DRAFT):
        """Initialise and register a new agent.

        Generate a unique identifier and record the creation
        timestamp in UTC. Register the agent in the shared
        in-memory collection after validating its initial status.

        Args:
            name: The human-readable name of the agent.
            description: A description of the agent's purpose
                and responsibilities.
            version: The version identifier of the agent.
            status: The initial lifecycle status. Defaults to
                AgentStatus.DRAFT.

        Raises:
            TypeError: If the provided status is not an instance
                of AgentStatus.
        """
        self.id = uuid.uuid4()
        self.name = name
        self.description = description
        self.version = version 
        if not isinstance(status, AgentStatus):
            raise TypeError("status must be an AgentStatus")
        self._status = status
        if not isinstance(self._status, AgentStatus):
            raise TypeError("wrong assignment to Agent status")
        self.created_at = datetime.now(timezone.utc)
        Agent.agents_by_id[self.id] = self

    @property
    def status(self):
        """Return the current lifecycle status of the agent.

        Provide read-only access through the public status
        property. Lifecycle changes are managed through the
        activate() and archive() methods.

        Returns:
            The current AgentStatus of the agent.
        """
        return self._status

    def archive(self) -> None:
        """Archive the agent while preserving its registration.

        Transition the agent to the ARCHIVED state. The agent
        remains accessible through the in-memory collection.

        Warns:
            UserWarning: If the agent is already archived.
        """
        if self._status == AgentStatus.ARCHIVED:
            warnings.warn(f"the agent {self.id} is already archived")
        self._status = AgentStatus.ARCHIVED

    def activate(self) -> None:
        """Activate an agent that is currently in the draft state.

        Transition the agent from DRAFT to ACTIVE. If the agent
        is already active or archived, its status remains unchanged.
        """
        if self._status == AgentStatus.DRAFT:
            self._status = AgentStatus.ACTIVE



        





