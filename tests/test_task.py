import unittest
import uuid

from agentlens.task import Task, TaskStatus 

class TaskTests(unittest.TestCase):

    def setUp(self):
        self.task = Task(
            agent_id = uuid.uuid4(),
            description = "Review invoice INV-001"
        )

    def test_pending_task_can_start(self):
        self.task.start()

        self.assertEqual(self.task.status, TaskStatus.RUNNING)

    def test_pending_task_cannot_complete(self):

        with self.assertRaises(ValueError):
            self.task.complete()

        self.assertEqual(self.task.status, TaskStatus.PENDING)

    def test_new_task_is_pending(self):

        self.assertEqual(self.task.status, TaskStatus.PENDING)

    def test_running_task_can_complete(self):
        self.task.start()
        self.task.complete()
        self.assertEqual(self.task.status, TaskStatus.COMPLETED)

    def test_running_task_can_fail(self):
        self.task.start()
        self.task.fail()
        self.assertEqual(self.task.status, TaskStatus.FAILED)

    def test_completed_task_cannot_restart(self):
        self.task.start()
        self.task.complete()
        with self.assertRaises(ValueError):
            self.task.start()

    def test_failed_task_cannot_restart(self):
        self.task.start()
        self.task.fail()
        with self.assertRaises(ValueError):
            self.task.start()
        