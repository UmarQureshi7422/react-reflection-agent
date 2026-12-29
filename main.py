"""
Custom ReAct + Reflection Agent
Pure Python implementation; no agent framework required.

Run:
  python main.py
  python main.py --question "Calculate 17 * 23"
  python main.py --question "Fetch post 1 from the API"

Optional model API:
  Set MODEL_API_KEY, MODEL_API_URL, and MODEL_NAME environment variables.
  The default endpoint is OpenAI-compatible, but can be changed for another provider.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import operator
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Dict, List, Optional


# ---------- Data structures ----------
@dataclass
class Action:
    kind: str                         # "tool" or "final"
    tool: Optional[str] = None
    tool_input: Optional[Dict[str, Any]] = None
    answer: Optional[str] = None


@dataclass
class Observation:
    ok: bool
    content: Any
    error: Optional[str] = None


# ---------- Tools ----------
class CalculatorTool:
    """A safe arithmetic calculator. It does not use eval()."""
    name = "calculator"

    OPS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod,
        ast.FloorDiv: operator.floordiv,
        ast.UAdd: operator.pos,
        ast.USub: operator.neg,
    }

    def _evaluate(self, node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in self.OPS:
            left, right = self._evaluate(node.left), self._evaluate(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError("Exponent is too large for this demo.")
            return self.OPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in self.OPS:
            return self.OPS[type(node.op)](self._evaluate(node.operand))
        raise ValueError("Only basic arithmetic expressions are supported.")

    def run(self, tool_input: Dict[str, Any]) -> Any:
        expression = str(tool_input.get("expression", "")).strip()
        if not expression:
            raise ValueError("Missing 'expression' input.")
        if len(expression) > 120:
            raise ValueError("Expression is too long.")
        tree = ast.parse(expression, mode="eval")
        result = self._evaluate(tree.body)
        return {"expression": expression, "result": result}


class JsonApiTool:
    """GETs a public sample post from JSONPlaceholder."""
    name = "api"

    def run(self, tool_input: Dict[str, Any]) -> Any:
        post_id = tool_input.get("post_id")
        if not isinstance(post_id, int) or post_id < 1:
            raise ValueError("'post_id' must be a positive integer.")
        url = f"https://jsonplaceholder.typicode.com/posts/{post_id}"
        request = urllib.request.Request(
            url, headers={"User-Agent": "Custom-ReAct-Agent/1.0"}
        )
        try:
            with urllib.request.urlopen(request, timeout=8) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raise RuntimeError(f"API returned HTTP {exc.code}.") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Could not reach API: {exc.reason}") from exc
        if not payload or "id" not in payload:
            raise RuntimeError(f"No post found for ID {post_id}.")
        return payload


# ---------- Reasoning engines ----------
class RuleBasedBrain:
    """
    Offline demonstration brain. It is intentionally simple and transparent.
    For open-ended reasoning, configure an LLM API (see LLMBrain below).
    """
    
    
    def decide(self, task: str, history: List[Dict[str, Any]]) -> Action:

        # CASE 1: Previous tool failed. Choose a recovery based on the error.
        if history and history[-1].get("reflection"):
            last = history[-1]
            error = last["error"]

            if "Could not reach API" in error:
                print("[RECOVERY] Network problem. Retrying once.")
                return Action("tool", last["action"], last["input"])

            if "post_id" in error and "reflection test" in task.lower():
                print("[RECOVERY] Correcting invalid API input.")
                return Action("tool", "api", {"post_id": 1})

            return Action("final", answer=f"I could not complete this task. {error}")

        # CASE 2: Tool execution succeeded.
        if history and "observation" in history[-1]:
            recovered = any("error" in item for item in history)
            prefix = "Recovery successful! " if recovered else ""
            return Action(
                kind="final",
                answer=f"{prefix}Tool result: {json.dumps(history[-1]['observation'])}"
            )

        # CASE 3: Deliberately trigger an error for testing.
        if "reflection test" in task.lower():

            return Action(
                kind="tool",
                tool="api",
                tool_input={"post_id": 0}
            )

        # CASE 4: Detect mathematical expressions, including parentheses.
        match = re.search(r"[\d(\-][\d\s.+\-*/%()]*[\d)]", task)

        if match and re.search(r"[\d)]\s*[+\-*/%]", match.group()):
            return Action(
                kind="tool",
                tool="calculator",
                tool_input={"expression": match.group()}
            )

        # CASE 5: Detect API requests.
        post_match = re.search(
            r"\bpost\s*(?:with\s*)?(?:id\s*)?#?\s*(\d+)\b",
            task,
            re.I
        )

        if post_match or "fetch post" in task.lower() or "api" in task.lower():

            post_id = int(post_match.group(1)) if post_match else 1

            return Action(
                kind="tool",
                tool="api",
                tool_input={"post_id": post_id}
            )

        # CASE 6: Default response.
        return Action(
            kind="final",
            answer=(
                "I am the offline demo brain. Try a request such as "
                "'Calculate 17 * 23' or 'Fetch post 1 from the API'. "
                "For general natural-language tasks, configure a model API."
            )
        )


    def reflect(self, task: str, tool_name: str, tool_input: Dict[str, Any],
                error: str, attempt: int) -> str:
        return (
            f"Reflection after attempt {attempt}: the {tool_name} tool failed "
            f"with '{error}'. Check the input and avoid repeating the same failing action."
        )


class LLMBrain:
    """Minimal OpenAI-compatible Chat Completions client using urllib only."""
    def __init__(self):
        self.api_key = os.environ["MODEL_API_KEY"]
        self.api_url = os.getenv(
            "MODEL_API_URL", "https://api.openai.com/v1/chat/completions"
        )
        self.model = os.getenv("MODEL_NAME", "gpt-4o-mini")

    def _chat(self, messages: List[Dict[str, str]]) -> str:
        body = json.dumps({
            "model": self.model,
            "messages": messages,
            "temperature": 0.2
        }).encode("utf-8")
        req = urllib.request.Request(
            self.api_url, data=body, method="POST",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                data = json.loads(response.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"]
        except Exception as exc:
            raise RuntimeError(f"Model API request failed: {exc}") from exc

    @staticmethod
    def _parse_json(raw: str) -> Dict[str, Any]:
        cleaned = raw.strip()
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned)
        start, end = cleaned.find("{"), cleaned.rfind("}")
        if start < 0 or end < start:
            raise ValueError(f"Model did not return JSON: {raw}")
        return json.loads(cleaned[start:end + 1])

    def decide(self, task: str, history: List[Dict[str, Any]]) -> Action:
        system = (
            "You are the reasoning component of a small ReAct agent. "
            "Choose one action at a time. Available tools: calculator with input "
            "{'expression': string}; api with input {'post_id': positive integer}. "
            "Return ONLY JSON. For a tool: "
            '{"kind":"tool","tool":"calculator","tool_input":{"expression":"2+2"}}. '
            'For a final answer: {"kind":"final","answer":"..."}. '
            "Use observations in history. Do not claim a tool succeeded unless its "
            "observation says it succeeded."
        )
        raw = self._chat([
            {"role": "system", "content": system},
            {"role": "user", "content": json.dumps({"task": task, "history": history})}
        ])
        data = self._parse_json(raw)
        if data.get("kind") == "final":
            return Action("final", answer=str(data.get("answer", "")))
        if data.get("kind") == "tool" and data.get("tool") in {"calculator", "api"}:
            return Action("tool", data["tool"], data.get("tool_input") or {})
        raise ValueError(f"Invalid action returned by model: {data}")

    def reflect(self, task: str, tool_name: str, tool_input: Dict[str, Any],
                error: str, attempt: int) -> str:
        prompt = (
            "Reflect on this failed tool action. Identify the likely cause and a safer "
            "next step. Do not claim the action succeeded. Keep it under 80 words. "
            f"Task: {task}\nTool: {tool_name}\nInput: {tool_input}\n"
            f"Error: {error}\nAttempt: {attempt}"
        )
        return self._chat([{"role": "user", "content": prompt}])


# ---------- ReAct controller ----------
class ReActAgent:
    def __init__(self, brain, max_steps: int = 6, max_failures: int = 2):
        self.brain = brain
        self.tools = {
            "calculator": CalculatorTool(),
            "api": JsonApiTool()
        }
        self.max_steps = max_steps
        self.max_failures = max_failures

    def run(self, task: str) -> str:
        history: List[Dict[str, Any]] = []
        failures = 0

        for step in range(1, self.max_steps + 1):
            action = self.brain.decide(task, history)

            if action.kind == "final":
                answer = action.answer or "The agent did not provide an answer."
                print(f"\n[FINAL] {answer}")
                return answer

            if action.kind != "tool" or action.tool not in self.tools:
                history.append({"step": step, "error": "Invalid tool action."})
                failures += 1
                if failures >= self.max_failures:
                    break
                continue

            print(f"\n[THOUGHT] Step {step}: the brain selected a tool.")
            print(f"[ACTION] {action.tool} with {action.tool_input}")
            try:
                result = self.tools[action.tool].run(action.tool_input or {})
                observation = Observation(True, result)
                history.append({
                    "step": step, "action": action.tool,
                    "input": action.tool_input, "observation": result
                })
                print(f"[OBSERVATION] {result}")
            except Exception as exc:
                failures += 1
                error = f"{type(exc).__name__}: {exc}"
                print(f"[OBSERVATION - ERROR] {error}")
                reflection = self.brain.reflect(
                    task, action.tool, action.tool_input or {}, error, failures
                )
                print(f"[REFLECTION] {reflection}")
                history.append({
                    "step": step, "action": action.tool,
                    "input": action.tool_input, "error": error,
                    "reflection": reflection
                })
                if failures >= self.max_failures:
                    break

        final = ("I could not complete the task within the configured step/failure "
                 "limits. Review the observations and reflection messages above.")
        print(f"\n[FINAL] {final}")
        return final


def main():
    parser = argparse.ArgumentParser(description="Custom ReAct + Reflection Agent")
    parser.add_argument("--question", default="Calculate 17 * 23",
                        help="Task for the agent")
    args = parser.parse_args()

    brain = LLMBrain() if os.getenv("MODEL_API_KEY") else RuleBasedBrain()
    print("Custom ReAct + Reflection Agent")
    print("Reasoning engine:", "LLM API" if isinstance(brain, LLMBrain) else "Offline demo")
    agent = ReActAgent(brain, max_steps=6, max_failures=2)
    agent.run(args.question)


if __name__ == "__main__":
    main()
