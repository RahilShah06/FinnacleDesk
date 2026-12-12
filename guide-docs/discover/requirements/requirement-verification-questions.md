# Requirements Verification Questions - Module 2

Before writing the requirements, I need to clarify these points:

## Question 1: Rule text boundaries
When a rule's text runs from "the end of its heading to the start of the next heading," should this include:
- **A.** Only paragraph text (excluding any sub-lists or bullet points)
- **B.** All content including lists, bullets, and block quotes (Recommended)
- **C.** Only the first paragraph after the heading
- **D.** Other (please describe)

**Why:** The handbook has lists (e.g., grade limits under FIN-001) that need to be part of the rule's context for Gemini to give accurate answers.

[Answer]: 

---

## Question 2: Score clamping
The score is "1 minus the cosine distance that Chroma returns, kept between 0 and 1." Should we:
- **A.** Clamp negative scores to 0.0 and scores above 1 to 1.0 (Recommended)
- **B.** Return exactly what the formula gives, even if negative
- **C.** Return 0.0 for any unexpected distance values
- **D.** Other (please describe)

**Why:** Cosine distance is normally 0 to 2, so 1 minus distance can be -1 to 1. Clamping prevents confusing negative scores.

[Answer]: 

---

## Question 3: Rule ID extraction order in found_rule_ids
When finding "the rule IDs the reply first names them," should we:
- **A.** Return the first occurrence of each unique ID, in order they appear in the reply (Recommended)
- **B.** Return every occurrence, including duplicates
- **C.** Return only once, sorted by the passages' search scores
- **D.** Other (please describe)

**Why:** A reply might mention FIN-001 multiple times. The finance team wants to see sources in the order Gemini introduces them.

[Answer]: 

---

## Question 4: Empty result handling
If `split_into_rules()` finds no rules (malformed handbook), should we:
- **A.** Return an empty list and let the caller (build_index.py) handle it
- **B.** Raise a ValueError with a clear message (Recommended)
- **C.** Log a warning and return an empty list
- **D.** Other (please describe)

**Why:** An empty list could mean a bug in the regex or a corrupted handbook. Raising an error makes debugging clearer.

[Answer]: 

---

## Question 5: Whitespace in rule text
Should `split_into_rules()` normalize whitespace in the rule text?
- **A.** Strip leading/trailing spaces only, keep internal formatting (Recommended)
- **B.** Collapse all multiple spaces/newlines to single spaces
- **C.** Keep all whitespace exactly as in the source
- **D.** Other (please describe)

**Why:** Embeddings work better with clean text, but the original formatting (like lists) helps readability in citations.

[Answer]: 

---

## Question 6: Case sensitivity for rule IDs in found_rule_ids
When matching rule IDs in the reply, should we:
- **A.** Match case-sensitively (FIN-001 only, not fin-001) (Recommended)
- **B.** Match case-insensitively
- **C.** Normalize to uppercase before matching
- **D.** Other (please describe)

**Why:** The handbook uses uppercase (FIN-001), and Gemini should follow that format. Case-sensitive matching prevents false matches.

[Answer]: 

---

## Assumptions I'm making

1. **Chroma's query() returns results sorted by distance (best first)**: The given open_collection() uses cosine distance, and Chroma's default behavior is to return results closest first.

2. **RULE_ID_PATTERN matches cleaned headings**: After `clean_markdown()` runs, headings are in the format `### FIN-001 Meals` (without the `**` bold markers).

3. **The handbook structure is stable**: Each rule has exactly one heading with the pattern `### RULE_ID Title`, and rules appear sequentially without nested sections.

4. **TOP_K is sufficient**: Returning 5 passages gives Gemini enough context without exceeding token limits or overwhelming the citations list.

5. **embed_question() never fails**: Since tests use a fake embedder and production has the key validated at startup, we can assume the embedding call succeeds (errors are caught by the caller).
