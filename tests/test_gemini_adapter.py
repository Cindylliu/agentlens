from unittest.mock import Mock
import unittest
from agentlens.gemini_adapter import GeminiAdapter
from agentlens.gemini_client import GeminiClient
from agentlens.runtime import run
from agentlens.event_recorder import EventRecorder
from agentlens.tools.registry import ToolRegistry

from datetime import datetime, timezone
from unittest.mock import patch

class GeminiAdapterTests(unittest.TestCase):

    def test_callable_adapter(self):
        client = Mock(spec=GeminiClient)
        prompt = "Hello Gemini!"

        adapter = GeminiAdapter(client,prompt)
        self.assertTrue(callable(adapter))

    def test_adapter_returns_structured_response(self):
        client = Mock(spec=GeminiClient)
        prompt = "Hello Gemini!"
        client.generate.return_value = "Hello Cindy"

        adapter = GeminiAdapter(client, prompt)
        response = adapter([])
        client.generate.assert_called_once_with(prompt)
        self.assertEqual(response, {"final": "Hello Cindy"})

    def test_prompt_forwarded_correctly(self):
        client = Mock(spec=GeminiClient)
        prompt = "Hello Gemini!"

        adapter = GeminiAdapter(client, prompt)
        response = adapter([])
        test_message = client.generate.call_args.args[0]
        self.assertEqual(test_message, prompt)

    def test_runtime_integration(self):
        client = Mock(spec=GeminiClient)
        client.generate.return_value = "Hello Cindy"

        adapter = GeminiAdapter(client, "Hello Gemini!")
        registry = ToolRegistry()
        result = run(adapter, registry)

        self.assertEqual(result, "Hello Cindy")

    def test_event_recorder_integration(self):
        client = Mock(spec=GeminiClient)
        client.generate.return_value = "Hello Cindy"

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

