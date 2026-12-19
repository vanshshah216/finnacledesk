# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement split_into_rules() in build_index.py
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all matches with their start positions
- [x] Convert matches to a list so we can iterate and look ahead to the next heading
- [x] For each match, extract `rule_id` from group(1) and `title` from group(2)
- [x] Find where the current rule's text starts (after the heading line) using `match.end()`
- [x] Find where the text ends: at the start of the next heading, or at the end of the document
- [x] Extract the text slice, strip leading/trailing whitespace
- [x] Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- [x] Append dict with `rule_id`, `title`, `text`, `full_content` to results list
- [x] Return the list of rule dicts

**Why this step:** We're parsing structured markdown to extract individual rules. Using `finditer()` gives us both the matched text (ID and title) and the positions, which we need to know where each rule's body text starts and ends. The position of the next heading tells us where to stop, so no rule swallows another.

### Step 2: Implement search() in handbook_search.py
- [x] Call `embedding = embed_question(question)` to get the question vector
- [x] Call `collection = open_collection()` to get the ChromaDB collection
- [x] Query the collection: `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract the results: `ids`, `distances`, `metadatas` from the first (and only) query result
- [x] Iterate through the results, building a list of passage dicts
- [x] For each passage, calculate `score = max(0, min(1, 1 - distance))` to convert cosine distance to similarity score
- [x] Include `rule_id`, `title`, `text`, `source` from metadata, plus the calculated `score`
- [x] Return the list of passage dicts (already in best-first order from ChromaDB)

**Why this step:** This implements semantic search using vector embeddings. ChromaDB stores passage vectors and finds the nearest neighbors to the question vector using cosine distance. We convert distance to similarity (1 - distance) because lower distance = higher similarity. Clamping ensures scores stay in [0, 1] even if ChromaDB returns unexpected values.

### Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Create a set of rule IDs from passages: `found_ids = {p["rule_id"].upper() for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to extract all rule ID patterns from the reply text
- [x] Create an empty list `result` and a set `seen` to track IDs we've already added
- [x] For each ID found in the reply:
  - [x] Convert to uppercase for comparison
  - [x] Check if it's in `found_ids` and not in `seen`
  - [x] If both conditions are true, append to `result` and add to `seen`
- [x] Return `result` (IDs in reply order, deduplicated, filtered to only found IDs)

**Why this step:** This prevents hallucinated citations. Gemini might mention rule IDs that don't exist (like FIN-099) or that weren't in the retrieved passages. By filtering to only IDs present in the passages, we ensure every citation can be verified. We preserve reply order because that's the order the user will see them mentioned, and we deduplicate because citing FIN-001 five times only needs one citation entry.

### Step 4: Verify implementation matches requirements
- [x] Confirm `split_into_rules()` uses `RULE_ID_PATTERN` from the given code
- [x] Confirm rule text extraction stops at the next heading
- [x] Confirm `search()` uses `embed_question()` and `open_collection()` helpers
- [x] Confirm score is calculated as `1 - distance` and clamped to [0, 1]
- [x] Confirm `found_rule_ids()` uses the `RULE_ID` pattern from `handbook_search.py`
- [x] Confirm filtering is case-insensitive but returns uppercase IDs

**Why this step:** Final verification ensures we followed the requirements exactly and used the given helpers correctly.
