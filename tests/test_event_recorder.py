import unittest
from agentlens.event_recorder import EventRecorder
from datetime import datetime, timezone
from unittest.mock import patch

class EventRecorderTests(unittest.TestCase):
    def setUp(self):
        self.recorder = EventRecorder()

    def test_initially_empty(self):
        self.assertEqual(self.recorder.get_events(), [])
        
    def test_record_single_event(self):
        fixed_time = datetime(2026, 12, 17, 12, 0, 0, tzinfo=timezone.utc)

        with patch("agentlens.event_recorder.datetime") as mock_datetime:
            mock_datetime.now.return_value = fixed_time
            self.recorder.record("MODEL_REQUESTED","read_invoice")
        event = {
            "event_type": "MODEL_REQUESTED",
            "tool_name": "read_invoice",
            "timestamp": fixed_time.isoformat()
        }
        self.assertEqual(self.recorder.get_events(), [event])

    def test_event_order(self):
        fixed_time = datetime(2026, 12, 17, 12, 0, 0, tzinfo=timezone.utc)
        with patch("agentlens.event_recorder.datetime") as mock_time:
            mock_time.now.return_value = fixed_time
            self.recorder.record("MODEL_REQUESTED_1","read_invoice")
            self.recorder.record("MODEL_REQUESTED_2","read_invoice")
        events = [{
            "event_type": "MODEL_REQUESTED_1",
            "tool_name": "read_invoice",
            "timestamp": fixed_time.isoformat()
        }, {
            "event_type": "MODEL_REQUESTED_2",
            "tool_name": "read_invoice",
            "timestamp": fixed_time.isoformat()
        }]
        self.assertEqual(self.recorder.get_events(), events)

    def test_independent_recorders(self):
        fixed_time = datetime(2026, 12, 17, 12, 0, 0, tzinfo=timezone.utc)
        self.recorder_User1 = EventRecorder()
        self.recorder_User2 = EventRecorder()
        with patch("agentlens.event_recorder.datetime") as mock_time:
            mock_time.now.return_value = fixed_time
            self.recorder_User1.record("MODEL_REQUESTED_1","read_invoice")
            self.recorder_User2.record("MODEL_REQUESTED_2","read_invoice")
        event_1 = {
            "event_type": "MODEL_REQUESTED_1",
            "tool_name": "read_invoice",
            "timestamp": fixed_time.isoformat()
        }
        event_2 = {
            "event_type": "MODEL_REQUESTED_2",
            "tool_name": "read_invoice",
            "timestamp": fixed_time.isoformat()
        }
        self.assertEqual(self.recorder_User1.get_events(), [event_1])
        self.assertEqual(self.recorder_User2.get_events(), [event_2])

    def test_returned_history_is_independent(self):
        fixed_time = datetime(2026, 12, 17, 12, 0, 0, tzinfo=timezone.utc)
        with patch("agentlens.event_recorder.datetime") as mock_time:
            mock_time.now.return_value = fixed_time
            self.recorder.record("MODEL_REQUESTED")

        events = self.recorder.get_events()
        events.clear()
        event = {
            "event_type": "MODEL_REQUESTED",
            "tool_name": None,
            "timestamp": fixed_time.isoformat()
        }
        self.assertEqual(self.recorder.get_events(), [event])

