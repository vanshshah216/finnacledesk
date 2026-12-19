# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py`
**What changes:** Fill in the body of `split_into_rules(text)` function.

**Why:** This function parses the handbook markdown into individual rule passages that can be embedded and stored in ChromaDB. The rest of the file (download, cleaning, embedding, storage) already works.

**Changes:**
1. Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
2. For each match, extract the rule_id (group 1) and title (group 2)
3. Extract the text from the end of the current heading to the start of the next heading (or end of document)
4. Build the `full_content` string and return the list of dicts

### 2. `handbook_search.py`
**What changes:** Fill in the bodies of `search(question)` and `found_rule_ids(reply, passages)` functions.

**Why:** These functions implement the core RAG retrieval and citation filtering. The helper functions (`open_collection()`, `embed_question()`) are already provided.

**Changes:**
1. **`search(question)`**: Call `embed_question()`, call `open_collection()`, query the collection for TOP_K results, calculate scores from distances, build passage dicts with metadata
2. **`found_rule_ids(reply, passages)`**: Use the `RULE_ID` regex to find all IDs in the reply, filter to only IDs present in passages, deduplicate while preserving order, return the list

## Tests to Run

### Unit Tests
1. `uv run pytest tests/test_module2.py` - all 7 tests must pass (live test skipped by default)

### Integration Tests
2. `uv run build_index.py` - must end with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` - verify FIN-001 is cited
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - verify FIN-099 is NOT cited (made-up rule)

### System Tests
5. `uv run check.py` - all checks must pass

### Manual Verification
6. Key check on staged files: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` - must return nothing

## What We Will NOT Do

- **Not changing** any other files: `handler.py`, `main.py`, `ui/`, `tests/test_module2.py`, `gemini_client.py` remain unchanged
- **Not modifying** the given helper functions: `open_collection()`, `embed_question()` in `handbook_search.py`
- **Not changing** the download, cleaning, embedding, or storage logic in `build_index.py`
- **Not adding** new dependencies to `pyproject.toml` - ChromaDB 1.5.9 is already pinned
- **Not implementing** conversation history (that's Module 3)
- **Not adding** manual evaluation or relevance scoring beyond cosine similarity

## Implementation Approach

**RAG (Retrieval-Augmented Generation) explained:**
RAG means "find relevant documents, then ask the AI to answer using only those documents." It has three parts:

1. **Index building** (split_into_rules): Break the handbook into chunks (one per rule) that we can search
2. **Retrieval** (search): When someone asks a question, find the most relevant chunks by comparing the question's meaning (embedding vector) to each chunk's meaning using cosine similarity
3. **Source verification** (found_rule_ids): After Gemini answers, check which sources it actually cited, filtering out any it invented

This ensures answers come from verified company policy, not from Gemini's training data.
