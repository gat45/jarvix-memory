import unittest
from jarvix_memory.als_agent import Agent

class AgentTests(unittest.TestCase):
    def test_accept_records_once(self):
        records = []
        roles = []
        def model(role, payload):
            roles.append(role.split(":")[0])
            return '{"verdict":"ACCEPT","reason":"checked"}' if role.startswith("GOVERNANCE") else "draft"
        result = Agent(model, lambda task: ["source"], records.append).run("task")
        self.assertEqual(roles, ["PLANNING", "ENGINE", "RED TEAM", "EXPLORER", "GOVERNANCE"])
        self.assertEqual(len(records), 1)
        self.assertEqual(result["rounds"], 1)

    def test_reject_does_not_record(self):
        records = []
        result = Agent(lambda role, data: "invalid", lambda task: [], records.append, 2).run("task")
        self.assertEqual(result["verdict"], "REVISE")
        self.assertEqual(result["rounds"], 2)
        self.assertEqual(records, [])

    def test_empty_task(self):
        with self.assertRaises(ValueError):
            Agent(lambda r,d: "", lambda t: [], lambda r: None).run(" ")

if __name__ == "__main__":
    unittest.main()
