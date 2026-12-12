# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill the body of `call_gemini(message_text, system_instruction)` function (currently raises `NotImplementedError`)

**Why:** This is the only application code that needs implementation. Everything else (imports, MODEL_NAME, GeminiAPIError, @traceable decorator, handler, server, CLI, tests) is already written and working.

**Changes in order:**
1. Add tenacity retry decorator with `stop_after_attempt(3)`, `wait_exponential(multiplier=1, min=1, max=4)`, and `retry=retry_if_exception_type(Exception)`
2. Create inner function that makes the Gemini API call
3. Measure duration around the entire retry block
4. Create Gemini client with API key from environment
5. Call `generate_content()` with model, contents, and config
6. Extract text from response (or empty string if none)
7. Extract token counts from `usage_metadata`
8. Return dict with reply, usage_metadata, and duration
9. Wrap retry block in try/except to catch all failures and raise `GeminiAPIError`

## Tests to Run

### Existing tests (must all pass)
- `uv run pytest tests/test_module1.py` - 6 tests with fake Gemini (1 live test skipped by default)
  - Returns answer text
  - Returns real token counts from usage_metadata
  - Sends question and system instruction correctly
  - Reports call duration
  - Retries on failure
  - Gives up after 3 attempts

### Integration tests (must all pass)
- `uv run ask.py "What is FinnacleDesk?" --as E012` - CLI call must return reply with real token counts > 0
- `uv run check.py` - All 7 checks must pass, including live Gemini API call

### Manual verification at Finish
- Key check on staged files: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds nothing

## What We Will NOT Do

- **Not changing any given files:** `main.py`, `handler.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py` stay exactly as they are
- **Not modifying the given parts of `gemini_client.py`:** imports, `MODEL_NAME`, `GeminiAPIError` class, `@traceable` decorator line all stay unchanged
- **Not adding logging:** No logger calls in `call_gemini()` per guardrail G3
- **Not creating extra test files:** The existing tests cover all requirements; no need for additional tests
- **Not changing library versions:** `pyproject.toml` dependencies stay as specified
- **Not adding error filtering:** Per your answer to Q1 and Q5, we retry on all exceptions, not just specific types
- **Not reading .env file directly:** We use `os.getenv()` which loads from the environment (already set up by `load_dotenv()` at module level)

## Scope

This is one deliverable: the body of `call_gemini()`. The plan keeps it simple:
- One function implementation 
- One unit of work (the Gemini API call with retry logic)
- Approximately 25-35 lines of code inside the function body
