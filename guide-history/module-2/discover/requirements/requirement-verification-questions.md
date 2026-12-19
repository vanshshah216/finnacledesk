# Requirement Verification Questions - Module 2

## Question 1: Handling malformed or missing rule headings
If the handbook has text before the first rule heading, or sections that don't match the pattern, what should `split_into_rules()` do?

**Options:**
- A. Skip any text that doesn't match the pattern and only return matched rules ✓ **Recommended**
- B. Raise an error
- C. Include unmatched text as a separate "unknown" rule
- D. Other (please describe)

**Reason:** The test expects exactly 12 rules from the saved handbook. Skipping unmatched sections keeps the function simple and focused on valid rules.

[Answer]: 

---

## Question 2: Score boundary enforcement
If Chroma returns a cosine distance outside the expected [0, 1] range (edge case), how should we handle it?

**Options:**
- A. Clamp the score to [0, 1] using max(0, min(1, score)) ✓ **Recommended**
- B. Raise an error
- C. Return the raw score as-is
- D. Other (please describe)

**Reason:** The requirement says "score from 0 to 1, kept between 0 and 1," suggesting we should enforce boundaries. Clamping is defensive and prevents unexpected values.

[Answer]: 

---

## Question 3: Order of rule IDs when a reply mentions the same ID multiple times
If a reply says "Per FIN-001... and also FIN-001...", should `found_rule_ids()` include FIN-001 once or twice?

**Options:**
- A. Include each ID only once, at its first mention ✓ **Recommended**
- B. Include it every time it appears
- C. Count duplicates but deduplicate before returning
- D. Other (please describe)

**Reason:** The docstring says "in the order the reply first names them," suggesting we track first mention only. This matches typical citation behavior.

[Answer]: 

---

## Question 4: Case sensitivity for rule IDs in found_rule_ids()
Should we treat "fin-001", "FIN-001", and "Fin-001" as the same rule ID?

**Options:**
- A. Match case-insensitively but return the ID as it appears in passages (uppercase) ✓ **Recommended**
- B. Match case-sensitively (only uppercase matches)
- C. Match case-insensitively and return as found in the reply
- D. Other (please describe)

**Reason:** The handbook uses uppercase (FIN-001), but Gemini might vary capitalization. Matching insensitively is robust, but returning the canonical form from passages keeps citations consistent.

[Answer]: 

---

## Question 5: Whitespace handling in rule text extraction
Should leading/trailing whitespace and blank lines be stripped from each rule's text?

**Options:**
- A. Strip leading and trailing whitespace, preserve internal structure ✓ **Recommended**
- B. Keep all whitespace exactly as in the markdown
- C. Normalize all whitespace (collapse multiple spaces/newlines)
- D. Other (please describe)

**Reason:** The test checks that "2,500" is in the text, so we need to preserve content. Stripping edges keeps the text clean without losing structure.

[Answer]: 

---

## Assumptions

1. **Handbook structure**: We assume the handbook always uses the pattern `### **RULE-ID Title**` for headings, as shown in the saved copy and enforced by `RULE_ID_PATTERN`.

2. **ChromaDB query format**: We assume `collection.query()` returns a dict with keys `"ids"`, `"distances"`, `"metadatas"`, and `"documents"`, as per ChromaDB 1.5.9 API.

3. **Embedding dimensions**: We assume `embed_question()` and the stored passage embeddings have matching dimensions, as they use the same model (`gemini-embedding-2`).

4. **TOP_K vs actual results**: If the handbook has fewer than TOP_K rules, we return all matching rules rather than failing.

5. **Rule ID regex in found_rule_ids()**: We'll use the existing `RULE_ID` pattern from `handbook_search.py` (`\b[A-Z]+-\d{3}\b`) to find IDs in the reply text.

6. **Passage ordering**: We assume ChromaDB returns results ordered by distance (closest first) when we request `n_results=TOP_K`.
