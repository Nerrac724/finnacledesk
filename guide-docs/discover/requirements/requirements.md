# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send a question to Gemini's API and return the answer with accurate token counts and timing information. The function must handle transient failures by retrying up to 3 times before giving up.

## Functional Requirements

### R1: Call Gemini API with message and system instruction
The function creates a Gemini client using the API key from the environment variable `GEMINI_API_KEY`, then calls `generate_content()` with the specified model name, the user's message text, and a system instruction that tells Gemini how to behave.

**Test:** `test_it_sends_the_question_and_the_instruction()` verifies the model name, message text, and system instruction are passed correctly to the API.

### R2: Return the answer text
The function extracts the answer text from Gemini's response and returns it in the "reply" field. If Gemini returns no text (empty or blocked content), return an empty string.

**Test:** `test_it_returns_the_answer()` checks that the reply field contains Gemini's answer text.

### R3: Return real token counts from the response
The function reads three token counts from the response's `usage_metadata`: `prompt_token_count` (input), `candidates_token_count` (output), and `total_token_count`. These exact numbers are returned in a "usage_metadata" dict with keys "input_tokens", "output_tokens", and "total_tokens". Token counts are never estimated or invented - they come directly from Gemini's response.

**Test:** `test_it_returns_the_real_token_counts()` verifies the returned counts match the response's usage_metadata exactly.

### R4: Return call duration including retries
The function measures the time from when it starts until it returns (or raises an error), including all retry attempts and waits. This duration is returned in seconds as the "duration" field.

**Test:** `test_it_reports_how_long_the_call_took()` checks that duration is a number >= 0.

### R5: Retry failed calls up to 3 times total
When a call fails with any exception, the function retries. It makes at most 3 attempts in total (not 3 retries after the first attempt). Between attempts, it waits with exponential backoff: 1 second before the first retry, then 2 seconds, capped at 4 seconds maximum. This uses tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

**Test:** `test_a_failure_is_retried()` verifies that one failure leads to a second attempt that succeeds.

### R6: Raise GeminiAPIError after 3 failed attempts
If all 3 attempts fail, the function raises `GeminiAPIError` with a short message describing the failure. The handler catches this and shows the user a friendly "having trouble connecting" message.

**Test:** `test_it_gives_up_after_three_attempts()` verifies that after 3 failures, `GeminiAPIError` is raised and no more attempts are made.

## Guardrails

### G1: API key never leaves the environment
The `GEMINI_API_KEY` is read from `.env` using `os.getenv()`. The key is never printed to logs, console, or written to any file. It's passed only to `genai.Client()`.

**How enforced:** The code reads the key once with `os.getenv()` and passes it directly to the client constructor. No logging statements include the key. The final commit check searches staged files for key patterns and must find nothing.

**Test:** Manual check at Finish stage: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` prints nothing.

### G2: LangSmith tracing stays intact
The `@traceable` decorator above `call_gemini()` must not change. It records each call to LangSmith with the model name, token counts, and calculated cost. The decorator reads token counts from the "usage_metadata" dict that the function returns, so the structure must match what LangSmith expects.

**How enforced:** The given `@traceable` line is not modified. The function's return value includes "usage_metadata" with the exact keys that LangSmith reads.

**Test:** Visual inspection that the `@traceable` line is unchanged. `uv run check.py` calls the function and verifies it returns usage data.

### G3: No retries are logged
The function does not log retry attempts. This keeps logs clean during normal transient failures. Only application-level errors (like a final `GeminiAPIError` caught by the handler) are logged by `handler.py`, not by `call_gemini()`.

**How enforced:** No logger calls are added to `call_gemini()`. Tenacity's retry decorator is used without its logging callbacks.

**Test:** Visual inspection of the code confirms no logger statements in `call_gemini()`.

## Success Criteria

The module is complete when:

1. `uv run pytest tests/test_module1.py` - all tests pass (the live test is skipped unless `RUN_LIVE=1`)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - prints a reply with real token counts > 0 in the usage section
3. `uv run check.py` - all checks pass, including the actual Gemini API call
