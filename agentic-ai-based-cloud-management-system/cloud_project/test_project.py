import unittest

from agent import CloudAgent
from cloud import Cloud


class TestProject(unittest.TestCase):
    def setUp(self):
        self.cloud = Cloud()
        self.agent = CloudAgent(self.cloud, lambda q: True)

    def test_restarts_failed_server(self):
        self.cloud.services["web"]["failed"] = 1
        self.agent.run_cycle()
        self.assertEqual(self.cloud.services["web"]["failed"], 0)

    def test_scales_up(self):
        self.cloud.services["api"]["demand"] = 400
        self.agent.run_cycle()
        self.assertEqual(self.cloud.services["api"]["servers"], 7)

    def test_large_change_needs_approval(self):
        self.agent.approve = lambda q: False
        self.cloud.services["api"]["demand"] = 400
        self.agent.run_cycle()
        self.assertEqual(self.cloud.services["api"]["servers"], 2)

    def test_scales_down_after_calm_period(self):
        self.cloud.services["worker"]["demand"] = 50
        for _ in range(3):
            self.agent.run_cycle()
        self.assertEqual(self.cloud.services["worker"]["servers"], 2)


if __name__ == "__main__":
    unittest.main()
