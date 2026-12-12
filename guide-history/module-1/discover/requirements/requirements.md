# Requirements - Module 1: The Gemini Call

## Goal

Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can send employee questions to Gemini and receive answers with accurate token counts for cost tracking. The function must handle temporary API failures gracefully by retrying, and report the total time each call takes.

## Functional Requirements

### FR1: Send question to Gemini and return the answer
- **What:** Call the Gemini API with the employee's message text and the system instruction that tells Gemini it's a service desk assistant.
- **Implementation:** Use `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create a client, then call `client.models.generate_content()` with `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)`.
- **Test:** `test_it_returns_the_answer` checks the reply contains Gemini's text. `test_it_sends_the_question_and_the_instruction` verifies the message and system instruction are passed correctly.

### FR2: Return real token counts from Gemini's response
- **What:** Read the input, output, and total token counts from Gemini's `usage_metadata` and return them in the format LangSmith expects.
- **Implementation:** Extract `prompt_token_count`, `candidates_token_count`, `total_token_count` from `response.usage_metadata` and return them as a dict with keys `input_tokens`, `output_tokens`, `total_tokens`.
- **Why this matters:** LangSmith calculates the cost of each call from these numbers, so they must be real, not estimated.
- **Test:** `test_it_returns_the_real_token_counts` checks the returned dict matches Gemini's usage_metadata.

### FR3: Retry failed calls up to 3 attempts total
- **What:** If the API call raises an exception (network error, server overload, etc.), try again after a short wait. Allow up to 3 attempts in all.
- **Implementation:** Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`. This waits approximately 1 second after the first failure, 2 seconds after the second, giving Gemini time to recover from temporary overload.
- **Why this matters:** A busy API might return 503 or timeout briefly. Retrying makes the desk more reliable for employees.
- **Test:** `test_a_failure_is_retried` checks that one failure is followed by a successful retry. `test_it_gives_up_after_three_attempts` verifies that after 3 failures, the function raises `GeminiAPIError` (not trying a 4th time).

### FR4: Raise GeminiAPIError after 3 failed attempts
- **What:** If all 3 attempts fail, raise `GeminiAPIError` with a clear message so `handler.py` can show a friendly reply to the employee.
- **Implementation:** Let tenacity's retry logic exhaust, catch the final exception, and raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`.
- **Why this matters:** The handler turns this exception into "I'm having trouble connecting right now. Please try again in a moment," which is much better than showing employees a stack trace.
- **Test:** `test_it_gives_up_after_three_attempts` raises `GeminiAPIError` after 3 failures.

### FR5: Return the total duration including retries
- **What:** Measure the wall-clock time from the start of the function to when it returns (or raises an error), including any retry waits.
- **Implementation:** Record `time.time()` at the start, calculate `time.time() - start` at the end, and return it as `duration` in the result dict.
- **Why this matters:** The chat page shows "2.3s" under each answer. Employees need to know the actual time they waited, not just the time the successful attempt took.
- **Test:** `test_it_reports_how_long_the_call_took` checks that `duration` is a number >= 0.

## Guardrails

### G1: The API key never appears in logs, output, or files
- **What must never happen:** The `GEMINI_API_KEY` from `.env` must not be printed, logged, or written into any file.
- **How code enforces it:** `call_gemini()` only reads the key with `os.getenv("GEMINI_API_KEY")` and passes it directly to `genai.Client()`. It never prints or logs the key. The given code already has `logging.getLogger("httpx").setLevel(logging.WARNING)` to prevent the httpx library from logging request headers that might contain the key.
- **Test:** At Finish stage, run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files. If it prints any file names, the commit is blocked.

### G2: The @traceable decorator stays untouched
- **What must never happen:** The `@traceable` line above `call_gemini()` must not be changed or removed.
- **How code enforces it:** The requirement says "Only the body of `call_gemini()` is yours." The decorator and function signature are given.
- **Why this matters:** LangSmith reads the returned `usage_metadata` dict to log tokens and calculate cost for each call. Changing the decorator would break cost tracking.
- **Test:** Visual inspection during code review. The `@traceable` line must be identical to the given version.

### G3: Token counts come from Gemini, never estimated
- **What must never happen:** The function must not invent or calculate token counts. They must come directly from `response.usage_metadata`.
- **How code enforces it:** Read the three counts from the response object and return them. No math, no estimation.
- **Why this matters:** LangSmith's billing relies on accurate token counts. If we guessed the counts, the cost tracking would be wrong.
- **Test:** `test_it_returns_the_real_token_counts` checks the returned dict matches the response's usage_metadata exactly.

## How Each Requirement Will Be Tested

1. **FR1 (answer)**: Run `uv run pytest tests/test_module1.py::test_it_returns_the_answer` - must pass.
2. **FR2 (tokens)**: Run `uv run pytest tests/test_module1.py::test_it_returns_the_real_token_counts` - must pass.
3. **FR3 (retry)**: Run `uv run pytest tests/test_module1.py::test_a_failure_is_retried` - must pass.
4. **FR4 (error)**: Run `uv run pytest tests/test_module1.py::test_it_gives_up_after_three_attempts` - must pass.
5. **FR5 (duration)**: Run `uv run pytest tests/test_module1.py::test_it_reports_how_long_the_call_took` - must pass.
6. **All requirements together**: Run `uv run ask.py "What is FinnacleDesk?" --as E012` and verify it prints a reply with token counts > 0.
7. **Full desk integration**: Run `uv run check.py` and verify every check passes.

## Success Criteria

The requirements are met when:
- All tests in `tests/test_module1.py` pass (the live test is skipped unless `RUN_LIVE=1`).
- `uv run ask.py "What is FinnacleDesk?" --as E012` prints a JSON response with a reply and usage showing input_tokens, output_tokens, total_tokens all > 0.
- `uv run check.py` passes every check.
