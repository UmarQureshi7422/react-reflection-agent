import unittest
from main import Action, ReActAgent

class FakeBrain:
    def __init__(self):
        self.calls = 0
        self.seen_history = []
    def decide(self, task, history):
        self.seen_history.append(list(history))
        self.calls += 1
        if self.calls == 1:
            return Action("tool", "calculator", {"expression": "2+3"})
        return Action("final", answer="The calculator returned 5.")
    def reflect(self, task, tool_name, tool_input, error, attempt):
        return f"Reflection: correct the failed {tool_name} action."

class AgentLoopTests(unittest.TestCase):
    def test_observation_is_fed_into_next_decision(self):
        brain = FakeBrain()
        agent = ReActAgent(brain, max_steps=3)
        answer = agent.run("Calculate 2+3")
        self.assertEqual(answer, "The calculator returned 5.")
        self.assertEqual(brain.calls, 2)
        self.assertIn("observation", brain.seen_history[1][0])

if __name__ == "__main__":
    unittest.main()
