# Custom ReAct & Reflection Engine from Scratch

## 1. Project overview
This project implements a small agent control loop in **pure Python**. It follows:
**Reason → Act → Observe → Reflect (when needed) → Continue / Final answer**.

It includes:
- A calculator tool with safe AST-based arithmetic (no `eval`).
- An API tool that retrieves a sample post from JSONPlaceholder.
- A controller that chooses actions, executes tools, stores observations, and stops at a final answer.
- A reflection mechanism that examines tool errors and provides recovery guidance.
- An offline rule-based demo and an optional OpenAI-compatible model API brain.

No LangChain, LangGraph, CrewAI, AutoGen, or other agent framework is used.

## 2. Requirements
- Python 3.9 or later (the code uses only the Python standard library).
- Internet connection only for the API tool and optional model API.
- No `pip install` is required.

## 3. Run the project
Open a terminal in this folder:

```bash
python main.py
python main.py --question "Calculate 17 * 23"
python main.py --question "Fetch post 1 from the API"
```

Expected calculator result: `391`.

The offline brain supports simple demonstration requests. It is deliberately limited; it is not a general-purpose language model.

## 4. Enable a model API (optional)
Set environment variables before running:

**Windows PowerShell**
```powershell
$env:MODEL_API_KEY="YOUR_API_KEY"
$env:MODEL_API_URL="https://api.openai.com/v1/chat/completions"
$env:MODEL_NAME="YOUR_AVAILABLE_MODEL"
python main.py --question "Calculate 17 * 23"
```

**Windows CMD**
```cmd
set MODEL_API_KEY=YOUR_API_KEY
set MODEL_API_URL=https://api.openai.com/v1/chat/completions
set MODEL_NAME=YOUR_AVAILABLE_MODEL
python main.py --question "Calculate 17 * 23"
```

Use a model and endpoint enabled for your account. Do not hard-code or submit your API key. The client uses Python's `urllib`; no SDK is required. The endpoint is configurable for compatible providers.

## 5. Architecture

```mermaid
flowchart TD
    A[User Task] --> B[ReAct Controller]
    B --> C[Reasoning Brain]
    C --> D{Final answer or tool action?}
    D -->|Final| H[Return Answer]
    D -->|Tool| E[Tool Registry]
    E --> F[Calculator / API]
    F --> G[Observation]
    G --> I{Success?}
    I -->|Yes| B
    I -->|No| J[Reflection Mechanism]
    J --> K[Reflection added to history]
    K --> B
```

## 6. Main modules
| Component | Responsibility |
|---|---|
| `Action` | Represents a tool action or final answer |
| `Observation` | Represents successful output or an error |
| `CalculatorTool` | Evaluates supported arithmetic safely |
| `JsonApiTool` | Makes an HTTP GET request for a sample post |
| `RuleBasedBrain` | Offline demonstration decision-maker |
| `LLMBrain` | Optional model-backed decision-maker |
| `ReActAgent` | Runs the control loop and handles tool execution/reflection |

## 7. ReAct cycle
1. **Reason:** the brain interprets the task and chooses a next step.
2. **Act:** the controller executes the selected tool.
3. **Observe:** the tool result or error is added to the history.
4. **Reflect:** if an action fails, the brain examines the error and suggests a recovery.
5. **Continue:** the agent uses the updated history to choose another action or provide a final answer.

The code does not expose or claim to expose hidden chain-of-thought. Its visible trace consists of actions, tool inputs, observations, and concise recovery reflections.

## 8. Error handling and safety
- Invalid calculator syntax is rejected.
- Calculator expressions are parsed with `ast`; arbitrary Python code is not executed.
- API calls have a timeout and handle HTTP/network errors.
- The controller limits steps and failures to prevent endless loops.
- API keys are read from environment variables.
- A tool failure is recorded as an observation; it is not treated as a successful result.

## 9. Suggested experiments
1. Run `Calculate 17 * 23`.
2. Run `Fetch post 1 from the API` (requires internet).
3. With the LLM API enabled, ask for a calculation in natural language.
4. Ask for post ID `0` to test input validation/reflection.
5. Temporarily disconnect the internet and request an API post to observe network-error reflection.
6. Change `max_steps` and `max_failures` in `ReActAgent` and compare behavior.

## 10. Limitations
- The offline brain only recognizes a few demonstration patterns.
- JSONPlaceholder is a public demo API, not a production database.
- The reflection mechanism can diagnose and guide recovery, but it cannot guarantee that every error can be repaired.
- The model API mode depends on provider access, model availability, network connectivity, and valid credentials.
- This is an educational prototype, not a production autonomous agent.

## 11. Deliverables checklist
- [x] Pure Python control loop; no agent framework
- [x] Tool execution: calculator and API
- [x] Action/observation history
- [x] Reflection on tool failure
- [x] Step and failure limits
- [x] Offline demonstration mode
- [x] Optional model API integration
- [x] Setup instructions and test plan
