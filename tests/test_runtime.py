import unittest

from agentlens.runtime import run
from agentlens.mock_model import scripted_model
from agentlens.tools.registry import ToolRegistry
from agentlens.tools.invoice import (
    read_invoice,
    find_purchase_order
)
from agentlens.event_recorder import EventRecorder
from datetime import datetime, timezone
from unittest.mock import patch
import uuid
from unittest.mock import Mock 
from agentlens.task import Task, TaskStatus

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

    def test_successful_execution(self):
        self.maxDiff = None
        self.recorder = EventRecorder()
        fixed_time = datetime(2026, 12, 17, 12, 0, 0, tzinfo=timezone.utc)
        with patch("agentlens.event_recorder.datetime") as mock_time:
            mock_time.now.return_value = fixed_time
            run(scripted_model, self.registry, 5, self.recorder)
        events = self.recorder.get_events()

        actual = [
            (event["event_type"], event["tool_name"])
            for event in events
        ]

        expected = [
            ("MODEL_REQUESTED", None),
            ("TOOL_STARTED", "read_invoice"),
            ("TOOL_COMPLETED", "read_invoice"),
            ("MODEL_REQUESTED", None),
            ("TOOL_STARTED", "find_purchase_order"),
            ("TOOL_COMPLETED", "find_purchase_order"),
            ("MODEL_REQUESTED", None),
            ("TASK_COMPLETED", None)
        ]

        self.assertEqual(actual, expected)
    
    def test_failed_tool_execution(self):
        self.recorder = EventRecorder()
        fixed_time = datetime(2026, 12, 17, 12, 0, 0, tzinfo=timezone.utc)
        def model(result):
            return {
                "name": "read_invoice_RA",
                "arguments": {"invoice_id": "INV-001"}
            }   

        task = Task(agent_id=uuid.uuid4(), description="test-task")
        with patch("agentlens.event_recorder.datetime") as mock_time:
            mock_time.now.return_value = fixed_time
            with self.assertRaises(KeyError):
                run(model, self.registry, 5, self.recorder, task)

        event = [{
            "event_type": "MODEL_REQUESTED",
            "tool_name": None,
            "timestamp": fixed_time.isoformat(),
            "task_id":str(task.id)
        }, {
            "event_type": "TOOL_STARTED",
            "tool_name": "read_invoice_RA",
            "timestamp": fixed_time.isoformat(),
            "task_id":str(task.id)
        }, {
            "event_type": "TOOL_FAILED",
            "tool_name": "read_invoice_RA",
            "timestamp": fixed_time.isoformat(),
            "task_id":str(task.id)
        }]

        self.assertEqual(self.recorder.get_events(), event)
        self.assertEqual(task.status, TaskStatus.FAILED)
    
    def test_max_steps_exceeded(self):
        self.recorder = EventRecorder()
        fixed_time = datetime(2026, 12, 17, 12, 0, 0, tzinfo=timezone.utc)
        def model(result):
            return {
                "name": "read_invoice",
                "arguments": {"invoice_id": "INV-001"}
            }   
        task = Task(agent_id=uuid.uuid4(), description="test-task")
        with patch("agentlens.event_recorder.datetime") as mock_time:
            mock_time.now.return_value = fixed_time
            with self.assertRaises(RuntimeError):
                run(model, self.registry, 5, self.recorder, task)
            events = self.recorder.get_events()
            self.assertEqual(
                events[-1]["event_type"],
                "STEP_LIMIT_EXCEEDED"
            )
            self.assertEqual(task.status, TaskStatus.FAILED)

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
                "arguments": {"invoice_id": "INV-001"}
            }

        with self.assertRaises(KeyError):
            run(model, self.registry)

    def test_model_connection_failure_marks_task_failed(self):
        task = Task(uuid.uuid4(), "Review invoice")
        recorder = EventRecorder()

        model = Mock(
            side_effect=ConnectionError("Network unavailable")
        )
        with self.assertRaises(ConnectionError):
            run(
                model,
                self.registry,
                recorder=recorder,
                task=task
            )

        self.assertEqual(task.status, TaskStatus.FAILED)

        events = recorder.get_events()

        self.assertEqual(events[-1]["event_type"], "MODEL_REQUESTED")
    