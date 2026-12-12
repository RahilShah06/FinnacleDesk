# Code Generation Plan - Module 2

## Step 1: Implement split_into_rules() in build_index.py
- [x] Read the current function to understand its signature and docstring
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all heading matches
- [x] Convert iterator to list to calculate text boundaries
- [x] Loop through matches with index to get next heading position
- [x] For each rule: extract rule_id (group 1), title (group 2)
- [x] Calculate text start (after heading line) and text end (before next heading or EOF)
- [x] Extract and strip the text slice
- [x] Build full_content as f"{rule_id} {title}\n\n{text}"
- [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the results list
- [x] Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v` to verify

## Step 2: Implement search() in handbook_search.py
- [x] Read the current function to understand its signature and docstring
- [x] Call `embed_question(question)` to get query vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Call `collection.query(query_embeddings=[query_vector], n_results=TOP_K)`
- [x] Extract results from Chroma's response: ids, distances, metadatas
- [x] Loop through results (zip ids, distances, metadatas together)
- [x] For each result: calculate score = max(0.0, min(1.0, 1.0 - distance))
- [x] Build passage dict with metadata fields (rule_id, title, text, source) plus score
- [x] Append to results list
- [x] Return results list (Chroma returns them sorted best-first already)
- [x] Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v` to verify
- [x] Run `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v` to verify

## Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Read the current function to understand its signature and docstring
- [x] Build set of rule IDs from passages: `found_ids = {p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from reply text
- [x] Filter extracted IDs to keep only those in found_ids
- [x] Remove duplicates while preserving order (use dict.fromkeys() or manual loop)
- [x] Return the filtered list
- [x] Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v` to verify
- [x] Run `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v` to verify

## Step 4: Run all unit tests
- [x] Run `uv run pytest tests/test_module2.py` to verify all tests pass (live test skipped)
- [x] Check test output shows all tests passed except live test

## Step 5: Build the index
- [x] Run `uv run build_index.py` to build the full index
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that chroma_data/ directory is created

## Step 6: Integration test with ask.py - meal question
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the reply mentions meal limits
- [x] Verify citations include FIN-001
- [x] Verify citations list only rules the reply actually names (no extras)

## Step 7: Integration test with ask.py - non-existent rule
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation appears for FIN-099
- [x] Verify confidence level is "unsure" or similar (since FIN-099 wasn't found)

## Step 8: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify all lines pass (formatting, imports, type hints)
- [x] Fix any issues reported

## Step 9: Final verification
- [x] Review all three functions for clarity and correctness
- [x] Check that no changes were made to locked files or given helpers
- [x] Verify all success criteria from the module prompt are met
- [x] Ready for student approval

---

**Total steps:** 9 major steps, broken into 46 checkboxes
**Estimated completion:** All three functions are small (10-20 lines each), tests are already written, so this should complete in one implementation turn.
