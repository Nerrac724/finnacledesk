# Code Generation Plan: Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Calculate text boundaries: from end of current heading line to start of next heading (or EOF)
- [x] Extract and strip the text for each rule
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with keys: rule_id, title, text, full_content
- [x] Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` to verify 12 rules
- [x] Run `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text` to verify text boundaries

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query embedding vector
- [x] Call `open_collection()` to get the Chroma collection (no try/except, let exceptions propagate)
- [x] Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract the results: ids, distances, and metadatas from the query response
- [x] Build passage dicts: for each result, extract rule_id, title, text, source from metadata
- [x] Calculate score for each passage: `max(0, min(1, 1 - distance))`
- [x] Return the list of passages (Chroma already returns them best-first)
- [x] Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` to verify ranking
- [x] Run `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields` to verify scores and fields

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply
- [x] Build a set of valid rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Create an empty result list and a set to track already-seen IDs
- [x] Iterate through found IDs in order
- [x] For each ID: if it's valid and not seen yet, add it to results and mark as seen
- [x] Return the filtered list
- [x] Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` to verify filtering
- [x] Run `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source` to verify end-to-end

## Step 4: Run all unit tests
- [x] Run `uv run pytest tests/test_module2.py` and verify all pass (live test skipped)
- [x] Check the output for the summary line showing all tests passed
- [x] (Output: "6 passed, 1 skipped in 2.09s")

## Step 5: Build the index with real data
- [x] Run `uv run build_index.py` with the API key in .env
- [x] Verify the output ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory now exists
- [x] (Output: "Rules indexed: 12")

## Step 6: Test via CLI with real queries
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the response cites FIN-001
- [x] Verify citations list only contains FIN-001 or other rules the reply actually mentions
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation appears for FIN-099 (made-up rule)
- [x] (Meal limit: cited FIN-001 and HR-017, citations showed only FIN-001; FIN-099: no citations field)

## Step 7: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify every check passes (linting, type checking, etc.)
- [x] Fix any issues that appear
- [x] (Output: "Results: 8/8 checks passed")

## Step 8: Write test report
- [x] Document the real output from each test run
- [x] Quote the actual terminal output for verification
- [x] Confirm all success criteria are met
