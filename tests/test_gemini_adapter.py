from unittest.mock import Mock
import unittest
from agentlens.gemini_adapter import GeminiAdapter
from agentlens.gemini_client import GeminiClient
from agentlens.runtime import run
from agentlens.event_recorder import EventRecorder
from agentlens.tools.registry import ToolRegistry
from agentlens.tools.schema import ToolSchema
from copy import deepcopy
import json
from agentlens.tools.invoice import read_invoice

from datetime import datetime, timezone
from unittest.mock import patch

class GeminiAdapterTests(unittest.TestCase):

    def test_callable_adapter(self):
        client = Mock(spec=GeminiClient)
        prompt = "Hello Gemini!"

        adapter = GeminiAdapter(client,prompt)
        self.assertTrue(callable(adapter))

    def test_prompt_forwarded_correctly(self):
        client = Mock(spec=GeminiClient)
        response = Mock()
        response.output_text = "Hello Cindy"
        response.steps = []

        client.generate.return_value = response
        adapter = GeminiAdapter(client, "Hello Gemini!")

        adapter([])

        client.generate.assert_called_once_with("Hello Gemini!")

    def test_runtime_integration(self):
        client = Mock(spec=GeminiClient)
        response = Mock()
        response.output_text = "Hello Cindy"
        response.steps = []

        client.generate.return_value = response

        adapter = GeminiAdapter(client, "Hello Gemini!")
        registry = ToolRegistry()
        result = run(adapter, registry)

        self.assertEqual(result, "Hello Cindy")

    def test_event_recorder_integration(self):
        client = Mock(spec=GeminiClient)
        response = Mock()
        response.output_text = "Hello Cindy"
        response.steps = []

        client.generate.return_value = response

        adapter = GeminiAdapter(client, "Hello Gemini!")
        registry = ToolRegistry()
        self.recorder = EventRecorder()
        fixed_time = datetime(2026, 12, 17, 12, 0, 0, tzinfo=timezone.utc)
        with patch("agentlens.event_recorder.datetime") as mock_time:
            mock_time.now.return_value = fixed_time
            run(adapter, registry, recorder = self.recorder)

        event = [{
            "event_type": "MODEL_REQUESTED",
            "tool_name": None,
            "timestamp": fixed_time.isoformat()
        }, {
            "event_type": "TASK_COMPLETED",
            "tool_name": None,
            "timestamp": fixed_time.isoformat()
        }]

        self.assertEqual(self.recorder.get_events(), event)

    def test_connection_failure(self):
        client = Mock(spec=GeminiClient)
        client.generate.side_effect = ConnectionError(
            "Network unavailable"
        )
        registry = ToolRegistry()
        adapter = GeminiAdapter(client, "Hello Gemini!")

        with self.assertRaises(ConnectionError):
            run(adapter, registry)

    def test_adapter_accepts_tool_schemas(self):
        expected = [
            {
                "name": "read_invoice",
                "description": "Retrieve a single invoice record by its ID.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "invoice_id": {"type": "string"}
                    },
                    "required": ["invoice_id"]
                }
            },
            {
                "name": "find_purchase_order",
                "description": "Retrieve a single purchase order by its ID.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "purchase_order_id": {"type": "string"}
                    },
                    "required": ["purchase_order_id"]
                }
            }
        ]

        client = Mock(spec=GeminiClient)
        adapter = GeminiAdapter(client, "Hello Gemini!", expected)
        self.assertEqual(adapter.tool_schemas, expected)
        
    def test_adapter_defaults_to_empty_tool_schemas(self):
        client = Mock(spec=GeminiClient)
        adapter = GeminiAdapter(client, "Hello Gemini!")
        self.assertEqual(adapter.tool_schemas, [])

    def test_adapters_do_not_share_default_tool_schemas(self):
        client = Mock(spec=GeminiClient)
        
        adapter_1 = GeminiAdapter(client, "Hello Gemini!")
        adapter_2 = GeminiAdapter(client, "Hello Gemini!")

        adapter_1.tool_schemas.append({"name": "read_invoice"})
        self.assertEqual(adapter_2.tool_schemas, [])
        self.assertIsNot(
            adapter_1.tool_schemas,
            adapter_2.tool_schemas
        )

    def test_adapter_forwards_formatted_tools(self):
        client = Mock(spec=GeminiClient)
        response = Mock()
        response.output_text = "Hello Cindy"
        response.steps = []

        client.generate.return_value = response

        prompt = "Read invoice INV-001"

        schemas = [
            {
                "name": "read_invoice",
                "description": "Read an invoice"
            }
        ] 
        adapter = GeminiAdapter(client, prompt, schemas)

        adapter([])

        expected_tools = [
            {
            "type" : "function",
            "name": "read_invoice",
            "description": "Read an invoice"
            }
        ]

        client.generate.assert_called_once_with(
            prompt,
            tools = expected_tools
        )

    def test_adapter_does_not_modify_original_schemas(self):
        client = Mock(spec = GeminiClient)

        response = Mock()
        response.output_text = "Hello Cindy"
        response.steps = []

        client.generate.return_value = response

        schemas = [
            {
                "name": "read_invoice",
                "description": "Read an invoice"
            }
        ]

        original = deepcopy(schemas)
        adapter = GeminiAdapter(
            client,
            "Read invoice INV-001",
            schemas
        )

        adapter([])

        self.assertEqual(original, schemas)

    def test_adapter_without_tools_still_works(self):
        client = Mock(spec = GeminiClient)
        response = Mock()
        response.output_text = "Hello Cindy"
        response.steps = []

        client.generate.return_value = response

        adapter = GeminiAdapter(client, "Hello")
        result = adapter([])
        self.assertEqual(result, {"final": "Hello Cindy"})
        client.generate.assert_called_once_with("Hello")

    def test_adapter_returns_structured_response(self):
        # Arrange
        client = Mock(spec=GeminiClient)

        response = Mock()
        response.output_text = "Hello Cindy"
        response.steps = []

        client.generate.return_value = response

        adapter = GeminiAdapter(client, "Hello")

        # Act
        result = adapter([])

        # Assert
        self.assertEqual(result, {"final":"Hello Cindy"})

    def test_adapter_returns_tool_request(self):
        client = Mock(spec = GeminiClient)
        step = Mock()
        step.type = "function_call"
        step.name = "read_invoice"
        step.arguments = {"invoice_id": "INV-001"}

        response = Mock()
        response.output_text = None
        response.steps = [step]
        
        client.generate.return_value = response

        tool_schema = [
            {
                "name": "read_invoice",
                "description": "Read an invoice"
            }
        ]

        adapter = GeminiAdapter(client, "Hello Gemini!", tool_schema)
        expected = {"name":"read_invoice", "arguments":{"invoice_id": "INV-001"}}
        self.assertEqual(adapter([]), expected)

    def test_adapter_remembers_pending_tool_call(self):
        client = Mock(spec = GeminiClient)
        step = Mock()
        step.type = "function_call"
        step.name = "read_invoice"
        step.arguments = {"invoice_id": "INV-001"}

        response = Mock()
        response.output_text = None
        response.steps = [step]
        response.id = "interaction_001"
        step.id = "call_001"
        
        client.generate.return_value = response

        tool_schema = [
            {
                "name": "read_invoice",
                "description": "Read an invoice"
            }
        ]

        adapter = GeminiAdapter(client, "Hello Gemini!", tool_schema)
        adapter([])
        invoice = {"invoice_id": "INV-001", "amount": 780}
        result = adapter._format_tool_result(invoice)

        self.assertEqual(adapter._previous_interaction_id, "interaction_001")
        self.assertEqual(adapter._pending_call_id , "call_001")
        self.assertEqual(adapter._pending_tool_name, "read_invoice")
        self.assertEqual(result["type"], "function_result")
        self.assertEqual(result["name"], "read_invoice")
        self.assertEqual(result["call_id"], "call_001")
        self.assertEqual(json.loads(result["result"][0]["text"]), invoice)

    def test_multi_step_invoice_execution(self):
        client = Mock(spec = GeminiClient)
        registry = ToolRegistry()
        registry.register("read_invoice", read_invoice)
        adapter = GeminiAdapter(
            client,
            "Read invoice INV-001",
            registry.list_tool_schemas()
        )

        step = Mock()
        step.type = "function_call"
        step.name = "read_invoice"
        step.id = "call_001"
        step.arguments = {"invoice_id":"INV-001"}

        response_1 = Mock()
        response_1.id = "interaction_001"
        response_1.steps = [step]
        response_1.output_text = None 

        response_2 = Mock()
        response_2.steps = []
        response_2.output_text = "x"
        client.generate.side_effect = [response_1, response_2]

        result = run(adapter, registry)

        self.assertEqual(result, "x")
        self.assertEqual(client.generate.call_count, 2)

        second_call = client.generate.call_args_list[1]
        request_input = second_call.args[0]
        message = request_input[0]
        text = message["result"][0]["text"]
        invoice = json.loads(text)

        self.assertEqual(message["name"], step.name)
        self.assertEqual(message["call_id"], step.id)
        self.assertEqual(invoice["invoice_id"], "INV-001")
        self.assertEqual(invoice["amount"], 1500)
        self.assertEqual(
            second_call.kwargs["previous_interaction_id"],
            response_1.id
        )










