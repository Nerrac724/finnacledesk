# Execution Plan: Module 2

## Files to Change

### 1. `build_index.py` - `split_into_rules()` function
**What:** Implement the function that parses the cleaned handbook markdown into 12 rule dictionaries.

**How:** 
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from the end of the heading to the start of the next heading (or end of file)
- Strip leading/trailing whitespace from text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: rule_id, title, text, full_content

**Why this order:** This must be first because the tests need rules to exist, and `build_index.py` needs this function to run successfully.

### 2. `handbook_search.py` - `search()` function
**What:** Implement the semantic search that returns TOP_K passages ranked by similarity.

**How:**
- Call `embed_question(question)` to get the query vector
- Call `open_collection()` to get the Chroma collection (let any FileNotFoundError propagate)
- Call `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract results and build passage dicts with rule_id, title, text, source from metadata
- Calculate score as `max(0, min(1, 1 - distance))` for each result
- Return list of passages, best first (Chroma already returns them ranked)

**Why this order:** After split_into_rules() works, we need search() so the handler can find passages.

### 3. `handbook_search.py` - `found_rule_ids()` function
**What:** Filter the reply's cited rule IDs to only those the search actually found.

**How:**
- Use `RULE_ID.findall(reply)` to extract all uppercase rule IDs from the reply
- Build a set of valid IDs from passages: `{p["rule_id"] for p in passages}`
- Iterate through found IDs, keep only those in the valid set
- Use a set to track already-seen IDs, keeping only first occurrence
- Return the filtered list in reply order

**Why this order:** Last because it depends on search() producing passages, and the handler uses it to build citations.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module2.py` - all tests must pass except the live test (which needs the API key and is skipped by default)

2. **Build index:** `uv run build_index.py` - must end with "Rules indexed: 12"

3. **Integration tests via CLI:**
   - `uv run ask.py "What is my meal limit?" --as E012` - must cite FIN-001
   - `uv run ask.py "What does rule FIN-099 say?" --as E012` - must show no citation for FIN-099

4. **Code quality:** `uv run check.py` - all checks must pass

## What We Will Not Do

- **Not changing given code:** The download, embedding, and storage in `build_index.py` stay as-is. `open_collection()` and `embed_question()` in `handbook_search.py` are not modified. `handler.py`, `main.py`, `ui/` and the locked test file remain unchanged.

- **Not adding error handling in search():** We let exceptions propagate naturally, particularly the clear `FileNotFoundError` from `open_collection()`.

- **Not optimizing the index:** We're using Chroma's default HNSW algorithm with cosine distance as configured. Performance tuning is out of scope.

- **Not adding a similarity threshold:** We return TOP_K results regardless of score. The confidence calculation in handler.py already handles weak matches.

- **Not creating extra test files:** The locked tests are comprehensive. If needed later, extra tests can be added, but the module's scope is just the three functions.
