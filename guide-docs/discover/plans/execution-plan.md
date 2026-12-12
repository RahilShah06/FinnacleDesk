# Execution Plan - Module 1: The Gemini Call

## What Will Change

### File to modify:
1. **`gemini_client.py`** - Fill the body of `call_gemini(message_text, system_instruction)`

### Files that stay unchanged:
- `handler.py` - already calls `call_gemini()` and handles `GeminiAPIError`
- `main.py`, `ask.py`, `check.py`, `ui/` - given files that work
- `tests/test_module1.py` - locked test file
- `pyproject.toml` - library versions stay as they are
- `.env` - API keys stay in place

## Implementation Steps

### Step 1: Set up the retry decorator
Add tenacity's `@retry` decorator above the function body (below the `@traceable` line) with:
- `stop_after_attempt(3)` - maximum 3 attempts total
- `wait_exponential(multiplier=1, min=1, max=4)` - wait ~1s, then ~2s between retries

### Step 2: Measure start time
Record `start_time = time.time()` at the beginning so we can calculate total duration later.

### Step 3: Create the Gemini client and make the API call
- Create client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- If this raises an exception, tenacity will retry (up to 3 attempts total)

### Step 4: Extract the reply text
Get the answer text from `response.text`, or use empty string `""` if there's no text.

### Step 5: Extract token counts from usage_metadata
Read from `response.usage_metadata`:
- `prompt_token_count` → `input_tokens`
- `candidates_token_count` → `output_tokens`
- `total_token_count` → `total_tokens`

### Step 6: Calculate duration and return the result
- Calculate `duration = time.time() - start_time`
- Return dict with `reply`, `usage_metadata` dict, and `duration`

### Step 7: Handle exhausted retries
If all 3 attempts fail, tenacity will raise the last exception. Wrap the main logic in try/except to catch any exception after retries are exhausted and raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`.

## Tests to Write

No new tests needed - `tests/test_module1.py` is locked and contains all tests:
- `test_it_returns_the_answer` - checks reply is returned
- `test_it_returns_the_real_token_counts` - checks token counts match usage_metadata
- `test_it_sends_the_question_and_the_instruction` - checks parameters are passed correctly
- `test_it_reports_how_long_the_call_took` - checks duration is a number >= 0
- `test_a_failure_is_retried` - checks retry happens after one failure
- `test_it_gives_up_after_three_attempts` - checks exactly 3 attempts, then GeminiAPIError
- `test_live_gemini_answers` - (skipped) calls real Gemini with actual key

## Tests to Run

After writing the code:
1. `uv run pytest tests/test_module1.py` - all tests must pass (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - must print reply with token counts
3. `uv run check.py` - all checks must pass

## What Will NOT Be Done

- **No changes to handler.py** - it already handles the response correctly
- **No new test file** - the locked tests are sufficient for this module
- **No logging changes** - the existing logging setup is correct
- **No validation of API key** - let genai.Client handle missing keys (simpler error path)
- **No special handling of empty responses** - return empty string, let handler decide what to show
- **No configuration changes** - MODEL_NAME and library versions stay as given

## Scope

This is **one unit of work**: fill in one function body (~20-30 lines of code). The function signature, imports, constants, and decorator are already in place. Only the implementation inside `call_gemini()` needs to be written.
