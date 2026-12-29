import unittest
from main import CalculatorTool, RuleBasedBrain, ReActAgent


class CalculatorTests(unittest.TestCase):
    def setUp(self):
        self.tool = CalculatorTool()

    def test_basic_arithmetic(self):
        self.assertEqual(self.tool.run({"expression": "17 * 23"})["result"], 391)

    def test_parentheses_and_power(self):
        self.assertEqual(self.tool.run({"expression": "(2 + 3) ** 2"})["result"], 25)

    def test_reject_python_code(self):
        with self.assertRaises((ValueError, SyntaxError)):
            self.tool.run({"expression": "__import__('os').system('echo unsafe')"})

    def test_division_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            self.tool.run({"expression": "1 / 0"})


class BrainTests(unittest.TestCase):
    def test_math_request_selects_calculator(self):
        action = RuleBasedBrain().decide("Calculate 17 * 23", [])
        self.assertEqual(action.kind, "tool")
        self.assertEqual(action.tool, "calculator")


if __name__ == "__main__":
    unittest.main()
