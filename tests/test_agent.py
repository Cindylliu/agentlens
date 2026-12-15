import unittest
from uuid import UUID
from datetime import timedelta

from agentlens.agent import Agent
from agentlens.agent import AgentStatus
class AgentTests(unittest.TestCase):
    def make_agent(self):
        return Agent(name="Invoice Assistant", description="Reviews invoices", version="1.0")

    def test_registration(self):
        first = self.make_agent()
        second = self.make_agent()
        self.assertEqual(first.name, "Invoice Assistant")
        self.assertEqual(first.description, "Reviews invoices")
        self.assertEqual(first.version, "1.0")
        self.assertEqual(UUID(str(first.id)).version, 4)
        self.assertNotEqual(first.id, second.id)
        self.assertEqual(first.created_at.utcoffset(), timedelta(0))

    def test_archive_changes_only_one_agent(self):
        first = self.make_agent()
        second = self.make_agent()
        self.assertEqual(first.status.value, "draft")
        self.assertEqual(second.status.value, "draft")
        first.activate()
        second.activate()
        self.assertEqual(first.status.value, "active")
        self.assertEqual(second.status.value, "active")
        first.archive()
        self.assertEqual(first.status.value, "archived")
        self.assertEqual(second.status.value, "active")

    def test_agent_accepts_valid_statuses(self):
        #Arrange: Prepare the required data
        #Act: Execute the behaviour being tested
        #Assert: Verify the expected outcome
        for status in AgentStatus:
            with self.subTest(status=status):
                agent= Agent(name="Invoice Assistant", description="Reviews invoices", version="1.0", status = status)
                self.assertEqual(agent.status, status)

    def test_invalid_status_raises_type_error(self):
        with self.assertRaises(TypeError):
            Agent(name="Invoice Assistant", description="Reviews invoices", version="1.0", status="banana")






        

