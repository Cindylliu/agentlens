import unittest
from uuid import UUID
from datetime import timedelta

from agentlens.agent import Agent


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
        self.assertEqual(first.status.value, "active")
        first.archive()
        self.assertEqual(first.status.value, "archived")
        self.assertEqual(second.status.value, "active")
