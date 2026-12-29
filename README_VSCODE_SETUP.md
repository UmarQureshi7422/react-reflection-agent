# VS Code on Windows: quick start

1. Extract this ZIP.
2. In VS Code, choose File > Open Folder and select `react_reflection_project`.
3. Open Terminal > New Terminal.
4. Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\\Scripts\\Activate.ps1
```

If PowerShell blocks activation, use this once in the terminal:
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
Then activate again.

5. No package install is needed; this project uses Python's standard library.
6. Run tests:

```powershell
python -m unittest discover -s tests -v
```

7. Run normal calculator demo:

```powershell
python main.py --question "Calculate 17 * 23"
```

8. Demonstrate reflection and recovery:

```powershell
python main.py --question "reflection test"
```

Offline demo intentionally calls the API with invalid ID 0, logs the error/reflection,
then retries with corrected ID 1. This API call needs internet access.

9. Demonstrate API tool:

```powershell
python main.py --question "Fetch post 1 from the API"
```

## Optional LLM-backed reasoning
The project can use a compatible Chat Completions endpoint by setting environment
variables in the current PowerShell terminal. Keep keys private; never commit them.

```powershell
$env:MODEL_API_KEY="YOUR_API_KEY"
$env:MODEL_API_URL="https://api.openai.com/v1/chat/completions"
$env:MODEL_NAME="YOUR_AVAILABLE_MODEL"
python main.py --question "Calculate 17 * 23"
```
