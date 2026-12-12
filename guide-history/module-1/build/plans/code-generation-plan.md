# Code Generation Plan - Module 1: The Gemini Call

## File to Modify
`gemini_client.py` - fill the body of `call_gemini(message_text, system_instruction)`

## Implementation Steps

### Step 1: Add the retry decorator
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` above the function body, right below the existing `@traceable` line
- [x] This decorator will automatically retry the function up to 3 times if any exception is raised

**Why:** Tenacity's retry decorator wraps the entire function. If `generate_content()` raises an exception, tenacity catches it, waits (1s, then 2s), and calls the function again. After 3 failed attempts, it re-raises the exception so we can catch it and raise `GeminiAPIError`.

### Step 2: Wrap implementation in try/except for final error handling
- [x] Create a `try:` block to contain all the implementation
- [x] Create an `except Exception as e:` block at the end to catch any exception after all retries are exhausted
- [x] In the except block, raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`

**Why:** If the retry decorator exhausts all 3 attempts, it re-raises the last exception. We catch it and convert it to `GeminiAPIError` so `handler.py` can show a friendly message to the employee.

### Step 3: Record start time
- [x] At the beginning of the try block, add `start_time = time.time()`

**Why:** We need to measure the total duration including any retry waits, so we record the time at the very start.

### Step 4: Create Gemini client
- [x] Add `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`

**Why:** The genai SDK requires a client object. We pass the API key from the `.env` file (never printing or logging it).

### Step 5: Call the Gemini API
- [x] Add `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`

**Why:** This is the actual API call. We pass:
- `model=MODEL_NAME` (the constant "gemini-3.5-flash-lite")
- `contents=message_text` (the employee's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (tells Gemini it's FinnacleDesk)

### Step 6: Extract reply text
- [x] Add `reply = response.text if hasattr(response, 'text') else ""`

**Why:** Gemini's response has a `.text` attribute with the answer. If for some reason there's no text, we return an empty string rather than crashing.

### Step 7: Extract token counts from usage_metadata
- [x] Add `usage = response.usage_metadata`
- [x] Create the usage_metadata dict: `usage_metadata = {"input_tokens": usage.prompt_token_count, "output_tokens": usage.candidates_token_count, "total_tokens": usage.total_token_count}`

**Why:** LangSmith needs these exact field names to calculate cost. We read the counts directly from Gemini's response - never estimating or inventing them.

### Step 8: Calculate duration
- [x] Add `duration = time.time() - start_time`

**Why:** This gives us the total wall-clock time including any retries and waits, which is what the employee actually experienced.

### Step 9: Return the result
- [x] Return `{"reply": reply, "usage_metadata": usage_metadata, "duration": duration}`

**Why:** This is the structure `handler.py` expects and that LangSmith reads to log tokens and cost.

## Verification After Writing Code

After implementing all steps:

1. **Run tests:** `uv run pytest tests/test_module1.py`
   - All tests should pass (live test will be skipped)
   
2. **Test with real Gemini:** `uv run ask.py "What is FinnacleDesk?" --as E012`
   - Should print JSON with a reply and usage showing token counts > 0
   
3. **Run full checks:** `uv run check.py`
   - All 7 checks should pass

## Code Structure Overview

```python
@traceable(...)  # Given - stays as is
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """..."""  # Docstring stays as is
    
    try:
        # Step 3: Record start time
        start_time = time.time()
        
        # Step 4: Create client
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        
        # Step 5: Call API
        response = client.models.generate_content(...)
        
        # Step 6: Extract reply
        reply = response.text if hasattr(response, 'text') else ""
        
        # Step 7: Extract token counts
        usage = response.usage_metadata
        usage_metadata = {...}
        
        # Step 8: Calculate duration
        duration = time.time() - start_time
        
        # Step 9: Return result
        return {"reply": reply, "usage_metadata": usage_metadata, "duration": duration}
        
    except Exception as e:
        # Step 2: Convert any exception to GeminiAPIError
        raise GeminiAPIError("Gemini API unavailable after 3 attempts")
```
