# Test Report - Module 2

**Date:** 2026-12-12T17:21:28Z

## Unit Tests

**Command:** `uv run pytest tests/test_module2.py`

**Result:** All tests passed (live test skipped as expected)

```
......s                                                                                 [100%]
6 passed, 1 skipped in 5.98s
```

**Explanation:** 
- 6 tests passed: split_into_rules produces 12 rules, each with correct fields and boundaries; search() returns passages best-first with valid scores; found_rule_ids() filters correctly
- 1 skipped: the live test (`test_live_the_meal_question_finds_fin_001`) requires RUN_LIVE=1 flag

---

## Index Building

**Command:** `uv run build_index.py`

**Result:** Successfully built index with 12 rules

**Final output lines:**
```
2026-12-12 17:19:29,152 - __main__ - INFO - ✓ Index building complete!
2026-12-12 17:19:29,152 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-12 17:19:29,152 - __main__ - INFO -   - Index: chroma_data/
2026-12-12 17:19:29,152 - __main__ - INFO -   - Rules indexed: 12
```

---

## Integration Test 1: Meal limit question

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** Reply cites FIN-001, citations list contains only FIN-001

**Reply excerpt:**
```
Your meal limit depends on your grade (FIN-001):
* Grade 1: ₹1,500
* Grade 2: ₹2,000
* Grade 3: ₹2,500
```

**Citations:**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only...",
    "source": "FinWorks Finance Policy",
    "score": 0.71
  }
]
```

**Confidence:** `"level": "verified", "score": 0.71`

**Note:** The reply also mentions HR-017 (which defines grades), but HR-017 was not in the top 5 passages returned by the search, so it correctly does NOT appear in citations. This is exactly the behavior we want: only rules the search found are shown as sources.

---

## Integration Test 2: Non-existent rule FIN-099

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** No citations for FIN-099, confidence is "unsure"

**Reply:**
```
Based on the FinWorks handbook passages provided, there is no rule FIN-099 mentioned. 
The handbook passages provided do not cover this question. Please ask the Finance team.
```

**Citations:** None (the "citations" key is absent from the JSON response)

**Confidence:** 
```json
"confidence": {
  "level": "unsure",
  "score": 0.75,
  "note": "The answer cites no handbook rule."
}
```

**Explanation:** Even though the search found some passages (best score 0.75), Gemini correctly identified that FIN-099 doesn't exist, so found_rule_ids() returned an empty list, resulting in no citations.

---

## Code Quality Checks

**Command:** `uv run check.py`

**Result:** All 8 checks passed

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Checks verified:**
- .env settings loaded
- Web endpoints return expected responses
- API chat route works end-to-end
- Gemini connection works
- LangSmith tracing configured
- Handler returns valid response structure
- Handbook index exists

---

## Summary

All three functions implemented and tested:

1. **split_into_rules()**: Parses 12 rules from the handbook, each with rule_id, title, text, and full_content
2. **search()**: Returns TOP_K passages with scores from 0 to 1, best match first
3. **found_rule_ids()**: Filters reply's rule IDs to only those the search found, preventing hallucinated sources

All success criteria met. The desk now answers from the handbook instead of Gemini's memory, and only shows verifiable sources.
