# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Set up timing measurement
- [x] Import `time` module (already imported at top of file)
- [x] At the start of `call_gemini()`, record the start time with `start_time = time.time()`
- [x] At the end (in the return statement), calculate duration with `time.time() - start_time`

**Why:** We need to measure the total duration including all retry attempts and waits between them. By recording start_time at the very beginning and calculating duration at the very end, we capture everything.

### Step 2: Create the retry decorator
- [x] Add `@retry` decorator from tenacity above the inner API call function
- [x] Configure with `stop=stop_after_attempt(3)` - maximum 3 attempts total
- [x] Configure with `wait=wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, 2s, capped at 4s
- [x] Configure with `retry=retry_if_exception_type(Exception)` - retry on any exception

**Why:** Tenacity handles the retry logic for us. It will automatically retry when an exception occurs, wait between attempts with exponential backoff, and give up after 3 attempts. We use `Exception` as the base type to retry on all errors (per your answer to Q1 and Q5).

### Step 3: Create inner function that makes the API call
- [x] Define inner function `_make_call()` inside `call_gemini()`
- [x] Apply the `@retry` decorator to this inner function
- [x] Inside `_make_call()`: create the Gemini client with `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

**Why:** Tenacity's decorator needs to wrap the actual API call so it can retry it. By putting the call in an inner function, we keep the retry logic separate from the timing and response processing logic.

### Step 4: Call the inner function and handle failures
- [x] Wrap the call to `_make_call()` in a try/except block
- [x] In the try block: `response = _make_call()`
- [x] In the except block: catch all exceptions, raise `GeminiAPIError` with a descriptive message like "Failed to connect to Gemini after 3 attempts"

**Why:** After tenacity exhausts all 3 attempts, it re-raises the last exception. We catch this and convert it to our custom `GeminiAPIError` that the handler knows how to display to users.

### Step 5: Extract the reply text from response
- [x] Check if response has text: `reply = response.text if hasattr(response, 'text') and response.text else ""`
- [x] Use empty string if no text (per your answer to Q2)

**Why:** Gemini might return empty content or block content for safety reasons. We return empty string rather than treating it as an error, since it's still a valid API response with real token counts.

### Step 6: Extract token counts from response
- [x] Read from response.usage_metadata: `prompt_token_count`, `candidates_token_count`, `total_token_count`
- [x] Build usage_metadata dict with keys: `input_tokens`, `output_tokens`, `total_tokens`
- [x] Example: `usage_metadata = {"input_tokens": response.usage_metadata.prompt_token_count, ...}`

**Why:** LangSmith reads these exact field names from the dict we return. The @traceable decorator passes this data to LangSmith to calculate costs. We must use the real numbers from Gemini's response, never estimate them.

### Step 7: Return the complete result dict
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Return dict with three keys: `{"reply": reply, "usage_metadata": usage_metadata, "duration": duration}`

**Why:** The handler expects this exact structure. It displays the reply to the user and shows token counts and timing in the usage section.

### Step 8: Remove the NotImplementedError
- [x] Delete the line `raise NotImplementedError("Module 1: fill in call_gemini()")`

**Why:** This placeholder was there to indicate the function wasn't implemented yet. Our new implementation replaces it.

## Implementation Order

We'll implement these steps in order, completing the entire function body in one turn:
1. Timing setup (Step 1)
2. Inner function with API call (Step 3) 
3. Retry decorator on inner function (Step 2)
4. Try/except wrapper with error conversion (Step 4)
5. Response processing - text and tokens (Steps 5, 6)
6. Return statement with duration (Step 7)
7. Remove placeholder (Step 8)

## Expected Code Structure

```python
@traceable(...)  # Given - don't change
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """..."""  # Given docstring - don't change
    
    start_time = time.time()
    
    @retry(stop=..., wait=..., retry=...)
    def _make_call():
        client = genai.Client(...)
        response = client.models.generate_content(...)
        return response
    
    try:
        response = _make_call()
    except Exception as e:
        raise GeminiAPIError(...)
    
    reply = ...
    usage_metadata = {...}
    duration = time.time() - start_time
    
    return {"reply": reply, "usage_metadata": usage_metadata, "duration": duration}
```

## Verification After Implementation

After writing the code, we'll verify by running:
1. `uv run pytest tests/test_module1.py` - all 6 tests must pass
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - must show reply with real token counts
3. `uv run check.py` - all 7 checks must pass
