# Requirement Verification Questions - Module 1

## Question 1: Error types to retry
When Gemini's API call fails, which errors should we retry?

**A. Retry all errors (network issues, rate limits, overload, invalid requests)**  
**B. Retry only transient errors (network timeouts, 503 overload, 429 rate limits) but not client errors (invalid API key, bad request)** ⭐ **RECOMMENDED**  
**C. Retry only 503 "overload" errors**  
**D. Never retry - fail immediately on any error**  
**E. Other (please describe)**

**Why B:** The module prompt says "retry when Gemini is busy" (503 overload). Real production systems also retry network failures and rate limits (429), but don't retry bad requests or authentication errors that will never succeed.

[Answer]:A

---

## Question 2: What to do if the response has no text
Gemini might return a response with no text (empty or safety-blocked content).

**A. Raise GeminiAPIError so handler shows "having trouble connecting"**  
**B. Return an empty string "" for reply, with the real token counts** ⭐ **RECOMMENDED**  
**C. Retry the call up to 3 times**  
**D. Other (please describe)**

**Why B:** An empty response is still a valid API response with real token counts. The handler can decide what to show the user. Safety blocks or empty content are not connection failures.

[Answer]:B

---

## Question 3: Logging during retries
Should we log each retry attempt?

**A. Log every attempt at INFO level**  
**B. Log only the final failure at ERROR level** ⭐ **RECOMMENDED**  
**C. Log every attempt at DEBUG level**  
**D. Don't log retries at all**  
**E. Other (please describe)**

**Why B:** The module says `handler.py` turns `GeminiAPIError` into a friendly reply, so the final error is what matters. Logging every retry at INFO would clutter logs during normal transient failures. Tenacity can log retries at DEBUG if needed.

[Answer]: D

---

## Question 4: Duration measurement
"duration" should include the time spent on retries. Where do we measure?

**A. Around the entire retry block (includes all attempts and waits)** ⭐ **RECOMMENDED**  
**B. Only the successful call (excludes failed attempts)**  
**C. Sum of all attempt durations (excludes wait times between retries)**  
**D. Other (please describe)**

**Why A:** The docstring says "the seconds the call took, including any retries". The user cares about total time from request to answer, including waits.

[Answer]:A

---

## Question 5: Which exceptions trigger a retry
Tenacity needs to know which exceptions mean "try again".

**A. Retry on all exceptions**  
**B. Retry on Exception (the base class for most errors)** ⭐ **RECOMMENDED**  
**C. Retry only on specific Gemini API error types**  
**D. Other (please describe)**

**Why B:** The module prompt doesn't specify particular error types. The fake test client raises `RuntimeError("503 The model is overloaded")`, so we need to catch broad exceptions. After 3 attempts, we raise `GeminiAPIError` regardless of the original error.

[Answer]:A

---

## Assumptions

Based on the module prompt, tests, and existing code, I'm assuming:

1. **The `@traceable` decorator stays exactly as written** - it's marked as "given" and must not change
2. **Token counts come from `usage_metadata` attributes** - `prompt_token_count`, `candidates_token_count`, `total_token_count` as shown in the test's `FakeClient`
3. **The function returns a dict** - with keys "reply", "usage_metadata" (itself a dict with "input_tokens", "output_tokens", "total_tokens"), and "duration"
4. **Wait times use tenacity's defaults** - `wait_exponential(multiplier=1, min=1, max=4)` means: first retry after 1 second, second after 2 seconds (exponential backoff capped at 4 seconds)
5. **We don't modify `MODEL_NAME` or any imports** - they're given and working
