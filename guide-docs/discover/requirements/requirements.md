# Requirements - Module 2: RAG over the handbook

## Goal
The FinnacleDesk answers Finance questions from the company's handbook instead of from Gemini's general knowledge. The finance team needs to verify every answer, so the desk only shows as sources the handbook rules that the search actually found. A rule ID that Gemini invents (like FIN-099) must never appear as a citation.

## Functional Requirements

### FR1: Split the handbook into searchable passages
**What:** The handbook is split into 12 passages, one per rule, each holding the rule's ID (e.g., FIN-001), title (e.g., "Meals"), text (the rule's content), and full_content (the text that gets embedded).

**How:** `split_into_rules(text)` in `build_index.py` uses the given `RULE_ID_PATTERN` to find each heading like `### FIN-001 Meals`. A rule's text includes everything from the end of its heading to the start of the next heading (or end of file), including lists and block quotes, with leading and trailing whitespace stripped.

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks that 12 rules come back, each with a unique ID matching the pattern. `test_each_rule_has_its_id_title_and_text()` checks FIN-001 has its title "Meals", its text includes "2,500", and stops before FIN-003.

---

### FR2: Find the closest handbook passages by meaning
**What:** Given a question like "What is my meal limit?", the search returns the TOP_K (5) handbook passages closest by meaning, best match first, each with a score from 0 (unrelated) to 1 (identical meaning).

**How:** `search(question)` in `handbook_search.py` calls `embed_question()` to turn the question into a vector, then queries the Chroma collection (opened by `open_collection()`). The score is 1 minus the cosine distance Chroma returns, clamped between 0.0 and 1.0.

**Test:** `test_the_closest_rule_comes_first()` checks the best match (FIN-003) is first with a score above 0.99. `test_passages_are_best_first_with_all_their_fields()` checks scores descend, all are between 0 and 1, and each passage has rule_id, title, text, source, and score.

---

### FR3: Show only rule IDs the search found
**What:** If Gemini's reply mentions FIN-001 (which the search found) and FIN-099 (which the search didn't find), only FIN-001 appears in the citations list.

**How:** `found_rule_ids(reply, passages)` in `handbook_search.py` extracts all rule IDs from the reply using the RULE_ID pattern, filters them to only those in the passages list, and returns them in the order the reply first mentions them (duplicates removed).

**Test:** `test_only_rule_ids_the_search_found_are_kept()` checks a reply mentioning FIN-099 and FIN-001 returns only ["FIN-001"]. `test_a_made_up_rule_is_never_shown_as_a_source()` checks the full flow: handler gets passages with FIN-001 and FIN-011, Gemini replies with FIN-001 and FIN-099, citations list shows only FIN-001.

---

## Guardrails

**G1: No hallucinated sources**
- **Risk:** Gemini might invent plausible-sounding rule IDs like FIN-099 that don't exist in the handbook, misleading the finance team.
- **Mitigation:** `found_rule_ids()` acts as a filter: it only returns IDs that appear in the passages the search returned. The citation list is built from this filtered list, so a made-up ID never reaches the user.
- **Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` simulates Gemini returning FIN-099 and verifies it's absent from the citations.

**G2: Rule text boundaries**
- **Risk:** If a rule's text includes the next rule's heading or content, Gemini might cite the wrong rule for information.
- **Mitigation:** `split_into_rules()` stops each rule's text at the start of the next heading (the line matching RULE_ID_PATTERN), so no rule swallows another.
- **Test:** `test_each_rule_has_its_id_title_and_text()` checks FIN-001's text includes "2,500" but excludes "FIN-003".

**G3: Score validity**
- **Risk:** Cosine distance can produce values outside 0-2 in edge cases, leading to scores below 0 or above 1, which confuse confidence calculations.
- **Mitigation:** `search()` clamps the score with `max(0.0, min(1.0, 1 - distance))`, ensuring all scores stay in the valid range.
- **Test:** `test_passages_are_best_first_with_all_their_fields()` asserts `0.0 <= score <= 1.0` for every passage.

**G4: Keys never logged or committed**
- **Risk:** The Gemini API key could leak through logs, test output, or version control.
- **Mitigation:** Keys stay in `.env`. The given code uses `os.getenv()` to load them. Tests use a fake embedder (no real key). Before commit, run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` to check staged files (should print nothing).
- **Test:** Manual check at Finish stage.

---

## Out of Scope (Module 2)
- Conversation history: Module 2 ignores `message["history"]`; multi-turn context comes later.
- Re-ranking passages: We return Chroma's top 5 as-is, without a second scoring pass.
- Fallback to Gemini's memory: If the handbook has no good match, Gemini still answers from the passages (possibly saying "not covered"). Direct fallback to general knowledge is not implemented.

---

## Summary
Module 2 adds retrieval-augmented generation (RAG): the desk searches the handbook for relevant rules, gives them to Gemini as context, and shows only real sources. The three functions (`split_into_rules()`, `search()`, `found_rule_ids()`) work together to ensure the finance team sees accurate, verifiable citations.
