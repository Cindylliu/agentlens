import unittest

from agentlens.runtime import run
from agentlens.mock_model import scripted_model
from agentlens.tools.registry import ToolRegistry
from agentlens.tools.invoice import (
    read_invoice,
    find_purchase_order
)


class RuntimeTests(unittest.TestCase):

    def setUp(self):
        self.registry = ToolRegistry()

        self.registry.register(
            "read_invoice", read_invoice
        )

        self.registry.register(
            "find_purchase_order", find_purchase_order
        )

    def test_invoice_discrepancy(self):
        result = run(scripted_model, self.registry)
        self.assertEqual(result, 300)

    def test_successful_runFunction(self):
        model = lambda results: scripted_model(results, "INV-002")
        result = run(model, self.registry)
        self.assertEqual(result, 0)

    def test_immediately_finished_runFunction(self):
        def model(results):
            return {"final":0}
        result = run(model, self.registry, max_steps = 1)
        self.assertEqual(result, 0)

    def test_model_repeatedly_requests_tools(self):
        def model(results):
            return {
                "name": "read_invoice",
                "arguments": {"invoice_id": "INV-001"}
            }

        with self.assertRaises(RuntimeError):
            run(model, self.registry, max_steps=2)

    def test_model_requests_unknown_tool(self):
        def model(results):
            return {
                "name": "unknown_tool",
                "arguments": {}
            }

        with self.assertRaises(KeyError):
            run(model, self.registry)