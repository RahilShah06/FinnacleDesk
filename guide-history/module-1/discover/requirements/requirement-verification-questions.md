# Requirement Verification Questions - Module 1

## Question 1: Retry behavior on network errors
When Gemini returns a network error (like 503 overload), should the retry logic:
- **A) Retry any exception from the Gemini API** (Recommended - simple, covers transient failures)
- B) Only retry specific HTTP status codes (503, 429, 500)
- C) Only retry errors that explicitly mention "overload" or "rate limit"
- D) Other (please describe)

**Why I recommend A:** The tests show a generic `RuntimeError` being raised. Catching all exceptions during the API call and retrying makes the desk more resilient to any transient network or server issue. The 3-attempt limit prevents infinite loops.

[Answer]: A

---

## Question 2: What to do when Gemini returns empty text
If Gemini's response has no text (empty string or None), should `call_gemini()`:
- **A) Return empty string "" as the reply** (Recommended - let handler.py decide how to present it)
- B) Retry the call, treating empty response as a failure
- C) Raise GeminiAPIError
- D) Other (please describe)

**Why I recommend A:** An empty reply is a valid response (Gemini might have filtering rules that block certain outputs). The handler already checks for empty messages from the user, so it can handle empty replies too.

[Answer]: A."Return the empty string as it is."

---

## Question 3: Duration measurement for retries
When a call needs retries, should the returned duration include:
- **A) The total time including all retry waits** (Recommended - shows real wall-clock time employee waited)
- B) Only the successful call's duration, excluding retry waits
- C) Sum of all attempt durations, excluding waits between them
- D) Other (please describe)

**Why I recommend A:** From the desk's perspective, the employee waits the entire time from when they send the message until they get a reply. This total duration is most useful for understanding the user experience and service-level metrics.

[Answer]: A."Yes: the total time, including the retries and waits, as the docstring says."

---

## Question 4: Error message in GeminiAPIError
When all 3 attempts fail, what message should GeminiAPIError contain:
- **A) "Gemini API unavailable after 3 attempts"** (Recommended - clear, doesn't expose internals)
- B) The exact error from the last failed attempt
- C) A concatenation of all 3 error messages
- D) Other (please describe)

**Why I recommend A:** `handler.py` already turns the GeminiAPIError into a friendly message for the employee. The error message in the exception is logged and helps developers debug, but doesn't need every internal detail.

[Answer]: A."A short message such as 'Failed to reach Gemini after 3 attempts'; handler.py turns it into the friendly reply. Nothing logs the key or the settings."

---

## Question 5: Validation of API key presence
Should `call_gemini()` check that the API key exists before calling Gemini:
- A) Yes, raise GeminiAPIError immediately if key is missing or empty
- **B) No, let the genai.Client raise its own error, which triggers retry** (Recommended - simpler, one error path)
- C) Yes, but log a warning and attempt the call anyway
- D) Other (please describe)

**Why I recommend B:** If the key is missing, `genai.Client()` will raise an exception, which the retry logic will catch. After 3 attempts (which will all fail instantly), `call_gemini()` raises `GeminiAPIError`. This keeps the function simpler with one error-handling path.

[Answer]: A

---

## Question 6: Handling of system_instruction parameter
The `system_instruction` parameter might be an empty string. Should `call_gemini()`:
- **A) Pass it to Gemini as-is, even if empty** (Recommended - Gemini handles empty instructions gracefully)
- B) Skip the system_instruction in the config if it's empty
- C) Replace empty instruction with a default one
- D) Other (please describe)

**Why I recommend A:** The function signature says it takes a `system_instruction` string, and the test explicitly checks that it's passed to the config. Gemini's API accepts empty instructions without issue, so there's no need for special handling.

[Answer]: A

---

## Assumptions

Based on the code I've read, I'm making these assumptions unless you tell me otherwise:

1. **Token counts come directly from Gemini's response:** The `usage_metadata` object in the response has `prompt_token_count`, `candidates_token_count`, and `total_token_count` fields that we map to `input_tokens`, `output_tokens`, and `total_tokens`.

2. **The @traceable decorator stays untouched:** LangSmith reads the `usage_metadata` dict from the return value to calculate costs, so the structure must match what it expects.

3. **Only RuntimeError and similar exceptions need retry:** The tests show `RuntimeError` being raised by the fake client. Real network calls might raise other exceptions (httpx errors, genai SDK errors), and we'll retry any exception that occurs during the API call.

4. **The MODEL_NAME constant is correct:** I'll use `gemini_client.MODEL_NAME` exactly as defined in the file, without changing it.

5. **The retry timing from tenacity is acceptable:** Exponential backoff with multiplier=1, min=1, max=4 means attempts will wait approximately 1 second, then 2 seconds, giving Gemini time to recover from temporary overload.

6. **The function doesn't need to handle conversation history:** Module 1 sends only the current message. The `message_text` parameter is a single string, not a list of turns.

Please fill in your answers above, or type "use recommended" if you'd like me to proceed with all the recommended options (A for questions 1-5, A for question 6).
