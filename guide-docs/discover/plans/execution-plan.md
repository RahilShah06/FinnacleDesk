# Execution Plan - Module 2

## Files to change

### 1. `build_index.py` - Add split_into_rules()
**What:** Implement the `split_into_rules(text)` function that parses the cleaned handbook markdown and returns a list of rule dictionaries.

**Changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all headings with rule IDs
- For each match, extract rule_id (group 1) and title (group 2)
- Calculate text slice from end of one heading to start of the next
- Strip whitespace from each rule's text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: rule_id, title, text, full_content

**Lines affected:** Approximately lines 42-50 (the NotImplementedError and its replacement)

---

### 2. `handbook_search.py` - Add search()
**What:** Implement the `search(question)` function that finds the TOP_K closest handbook passages.

**Changes:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Query the collection with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- Extract results from Chroma's response structure
- For each result, calculate score as `max(0.0, min(1.0, 1 - distance))`
- Build result dicts with rule_id, title, text, source (from metadata) and score
- Return list sorted by score descending (Chroma returns them sorted, but we ensure it)

**Lines affected:** Approximately lines 60-70 (the NotImplementedError and its replacement)

---

### 3. `handbook_search.py` - Add found_rule_ids()
**What:** Implement the `found_rule_ids(reply, passages)` function that filters rule IDs to only those the search found.

**Changes:**
- Build a set of rule IDs from passages for fast lookup: `{p["rule_id"] for p in passages}`
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- Filter to keep only IDs that are in the passages set
- Remove duplicates while preserving order (first occurrence)
- Return the filtered list

**Lines affected:** Approximately lines 72-82 (the NotImplementedError and its replacement)

---

## Tests to run

### During development:
1. `uv run pytest tests/test_module2.py -v` - Run all locked tests (the live test will be skipped)
2. `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v` - Verify splitting works
3. `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v` - Verify search with fake index
4. `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v` - Verify ID filtering

### After implementation:
1. `uv run pytest tests/test_module2.py` - All tests should pass (live test skipped)
2. `uv run build_index.py` - Should end with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` - Should cite FIN-001
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - Should show no citation for FIN-099
5. `uv run check.py` - All checks should pass

---

## What we will NOT do

**Not changing:**
- The download logic in `build_index.py` (uses given HANDBOOK_URL and fallback)
- The embedding logic: `embed_passages()` in `build_index.py` and `embed_question()` in `handbook_search.py`
- The ChromaDB setup: `build_index()` function and `open_collection()`
- `handler.py` - already calls our functions correctly
- `tests/test_module2.py` - locked, no changes allowed
- Any UI files or `main.py`

**Not adding:**
- Re-ranking or filtering passages beyond what Chroma returns
- Caching of embeddings or search results
- Logging beyond what's already in the given code
- Error handling beyond what's needed for the tests (the given code handles API failures)
- Support for other document formats or multiple handbooks

---

## Implementation order

1. **First:** `split_into_rules()` - Foundation for everything else, easy to test in isolation
2. **Second:** `search()` - Needs split_into_rules() to work for the full flow, but tests use fake index
3. **Third:** `found_rule_ids()` - Pure Python logic, no dependencies on the other two
4. **Finally:** Integration testing with `build_index.py` and `ask.py`

This order lets us test each piece independently before combining them.
