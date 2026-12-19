# Requirements - Module 2: RAG over the Handbook

## Goal
Implement retrieval-augmented generation (RAG) for FinnacleDesk so it answers Finance questions using the company handbook instead of Gemini's general knowledge. The system must split the handbook into searchable rules, find relevant passages by semantic similarity, and show only verified sources—never citing rule IDs that Gemini invents.

## Functional Requirements

### FR1: Parse Handbook into Rules
`split_into_rules(text)` in `build_index.py` parses the cleaned handbook markdown and returns a list of rule dictionaries, one per rule, in document order. Each rule dict contains:
- `rule_id`: the ID matched by `RULE_ID_PATTERN` (e.g., "FIN-001")
- `title`: the rule's title (e.g., "Meals")
- `text`: the rule's content from the end of its heading to the start of the next heading, with leading/trailing whitespace stripped
- `full_content`: formatted as `"{rule_id} {title}\n\n{text}"` for embedding

The function uses the given `RULE_ID_PATTERN` regex (`### \*\*([A-Z]+-\d{3}) (.+?)\*\*`) to match headings. Text that doesn't match the pattern is skipped.

**Test:** Unit test `test_the_handbook_splits_into_its_12_rules()` verifies 12 rules are extracted with valid IDs. Unit test `test_each_rule_has_its_id_title_and_text()` checks FIN-001 has title "Meals", contains "2,500", and doesn't include FIN-003's content.

### FR2: Semantic Search over Handbook
`search(question)` in `handbook_search.py` finds the TOP_K (5) handbook passages most relevant to the question by semantic similarity. It:
1. Calls `embed_question(question)` to get the question's vector
2. Calls `open_collection()` to access the ChromaDB index
3. Queries the collection for the TOP_K nearest neighbors using cosine similarity
4. Returns a list of passage dicts, best match first, each containing:
   - `rule_id`, `title`, `text`, `source`: from the passage's metadata
   - `score`: relevance from 0 to 1, calculated as `1 - cosine_distance`, clamped to [0, 1]

**Test:** Unit test `test_the_closest_rule_comes_first()` verifies FIN-003 comes first when the fake embedder points to it, with score > 0.99. Unit test `test_passages_are_best_first_with_all_their_fields()` confirms descending score order, all scores in [0, 1], and all required fields present.

### FR3: Filter Reply Citations to Verified Sources
`found_rule_ids(reply, passages)` in `handbook_search.py` extracts rule IDs that the reply mentions and the search actually found, returning them in the order the reply first names them. This is plain Python string processing with no AI call. The function:
1. Uses the `RULE_ID` regex pattern (`\b[A-Z]+-\d{3}\b`) to find all rule IDs in the reply
2. Keeps only IDs that appear in the passages list (case-insensitive match, returning the uppercase form from passages)
3. Deduplicates, keeping each ID's first mention
4. Returns IDs in reply order

This prevents Gemini from inventing rule IDs like FIN-099 that don't exist in the handbook.

**Test:** Unit test `test_only_rule_ids_the_search_found_are_kept()` verifies that when the reply mentions FIN-099 and FIN-001 but passages contain only FIN-001 and FIN-003, the result is `["FIN-001"]`. Integration test `test_a_made_up_rule_is_never_shown_as_a_source()` confirms handler.py citations exclude FIN-099 when the reply mentions it but the search didn't find it.

## Guardrails

### GR1: Rule Text Boundaries
Each rule's text must stop at the next rule's heading, never swallowing subsequent rules. This ensures embeddings represent single rules, not merged content.

**Enforcement:** Code uses regex to find heading positions and extracts text between them.

**Test:** Unit test `test_each_rule_has_its_id_title_and_text()` verifies FIN-001's text doesn't contain "FIN-003".

### GR2: Score Validity
Search scores must be between 0 and 1, where 1 means perfect match and 0 means no similarity. Clamping handles any edge cases from ChromaDB.

**Enforcement:** Score calculation uses `max(0, min(1, 1 - distance))`.

**Test:** Unit test `test_passages_are_best_first_with_all_their_fields()` asserts all scores satisfy `0.0 <= s <= 1.0`.

### GR3: No Made-Up Sources
Citations must only include rule IDs that the search retrieved. A rule ID Gemini invents is never shown as a source, ensuring the finance team can verify every claim.

**Enforcement:** `found_rule_ids()` filters the reply's IDs against the passages list.

**Test:** Unit test `test_only_rule_ids_the_search_found_are_kept()` and integration test `test_a_made_up_rule_is_never_shown_as_a_source()` both verify filtering.

### GR4: Limited Scope
Only `build_index.py` (`split_into_rules()`) and `handbook_search.py` (`search()`, `found_rule_ids()`) change. The given helpers, download, embedding, handler, and locked tests remain unchanged. ChromaDB stays at version 1.5.9.

**Enforcement:** Code review and git diff verification.

**Test:** Visual inspection confirms changes only in specified functions; `pyproject.toml` diff shows no dependency changes.

### GR5: API Key Confidentiality
API keys stay in `.env` and are never printed or logged.

**Enforcement:** No code prints keys; key check script searches staged files.

**Test:** Key check command returns nothing: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`

## Success Criteria
1. `uv run pytest tests/test_module2.py` passes all tests (live test skipped)
2. `uv run build_index.py` ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, with citations listing only rules the reply names
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. `uv run check.py` passes all checks
