# Project Report: Custom ReAct & Reflection Engine from Scratch

## Title
Custom ReAct (Reasoning + Acting) and Reflection Engine Using Pure Python

## Abstract
This project develops a lightweight agent control loop from scratch in Python without using an agent framework. The agent receives a task, selects an action, executes a tool, observes the result, and continues until it generates a final response. Two tools are provided: a mathematical calculator and an API-based data retrieval tool. A reflection mechanism records tool failures, analyzes the error, and provides guidance for recovery. The prototype demonstrates the interaction between reasoning, action, observation, and error recovery in a simple autonomous-agent architecture.

## 1. Problem statement
Many tasks require more than producing a response in one step. An agent may need to select an external tool, execute it, interpret the result, and adjust its next action when an error occurs. The project addresses the problem of implementing this control process transparently, without relying on a prebuilt agent framework.

## 2. Objectives
1. Implement a ReAct control loop using core Python.
2. Represent tool actions and observations explicitly.
3. Integrate a calculator and an HTTP API tool.
4. Record tool outputs and failures in an interaction history.
5. Add a reflection mechanism for diagnosing failed actions.
6. Limit the number of steps and failures to prevent infinite execution.
7. Demonstrate the design with repeatable test cases.

## 3. Scope
The prototype supports arithmetic expressions and retrieval of sample post data from a public demo API. An offline demonstration brain is included. An optional OpenAI-compatible model API can be configured for model-driven action selection. The project is an educational prototype and is not intended for unrestricted production use.

## 4. Tools and technologies
- Python 3.9+
- Python standard library: `ast`, `operator`, `urllib`, `json`, `dataclasses`, `argparse`, `os`, `re`
- JSONPlaceholder sample REST API
- Optional OpenAI-compatible Chat Completions API

## 5. System design
### 5.1 Components
- **Reasoning brain:** selects a tool action or a final answer.
- **Controller:** manages the loop, executes actions, and tracks limits.
- **Tool registry:** maps tool names to tool implementations.
- **Calculator:** safely evaluates supported arithmetic.
- **API tool:** sends an HTTP GET request and parses JSON.
- **Observation/history:** stores successful outputs and failures.
- **Reflection:** interprets a failure and gives the next-step guidance.

### 5.2 Workflow
User task → Reason → Action → Tool execution → Observation → (if failure: Reflection) → next reasoning step → Final answer.

## 6. Implementation details
The `Action` data class stores the action type, selected tool, input, or final answer. The calculator parses expressions into an abstract syntax tree and permits only selected arithmetic operators. The API tool validates the post ID, performs a GET request, applies a timeout, and handles network and HTTP errors. The controller asks the brain for an action, executes the corresponding tool, and appends the result to history. If execution fails, the controller calls the reflection method and stores its output in history. Maximum-step and maximum-failure limits prevent uncontrolled loops.

## 7. Testing and results
Complete this section after running the program on your own machine. Record actual output; do not claim a test passed unless you ran it.

| Test | Input | Expected behavior | Actual result |
|---|---|---|---|
| T1 | `Calculate 17 * 23` | Calculator returns 391 | To be filled |
| T2 | `Fetch post 1 from the API` | API returns JSON post data (internet required) | To be filled |
| T3 | Calculator input `1 / 0` through a tool action | Error is recorded and reflection is triggered | To be filled |
| T4 | API post ID `0` through a tool action | Input validation error and reflection | To be filled |
| T5 | API request with no internet | Network error is recorded; no false success is reported | To be filled |
| T6 | Task beyond offline brain patterns | Offline limitation is explained | To be filled |

## 8. Discussion
The prototype separates decision-making from tool execution. This makes it easier to add tools without rewriting the controller. Explicit observations allow the agent to use tool results rather than assuming an action succeeded. Reflection adds a recovery step after failure. The quality of the recovery depends on the reasoning brain: the offline brain is intentionally simple, while the optional model-backed brain can interpret a wider range of tasks.

## 9. Limitations
The offline brain recognizes only a small set of patterns. The API depends on a third-party demo service and network access. A reflection message does not guarantee successful recovery. Model-backed operation requires valid API credentials and an available compatible model. The implementation uses a bounded loop and a small tool set.

## 10. Future enhancements
- Add more tools such as weather, search, or file operations.
- Add structured logging and persistent conversation history.
- Add retries with exponential backoff for temporary network errors.
- Add schema validation for model-generated actions.
- Add a human approval step before sensitive tool actions.
- Add more systematic evaluation metrics for task success and recovery rate.

## 11. Conclusion
The project demonstrates a custom ReAct-style control loop in pure Python. It connects reasoning, tool execution, observation, and reflection in a modular architecture. The calculator and API tools demonstrate two different tool types, while error recording and reflection show how the agent can respond to failures. The result is a small, extensible educational foundation for understanding tool-using AI agents.

## References
1. Yao, S. et al. (2022). *ReAct: Synergizing Reasoning and Acting in Language Models*. arXiv:2210.03629. https://arxiv.org/abs/2210.03629
2. Python documentation, `ast` module: https://docs.python.org/3/library/ast.html
3. Python documentation, `urllib.request`: https://docs.python.org/3/library/urllib.request.html
4. JSONPlaceholder: https://jsonplaceholder.typicode.com/
