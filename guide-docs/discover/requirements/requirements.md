# Requirements: Module 2 - RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance policy questions using the company handbook instead of Gemini's general knowledge. The desk must show only verified sources: rule IDs that the search actually found, never made-up IDs like FIN-099.

## Functional Requirements

### FR1: Split the handbook into searchable passages
**What:** Parse the handbook markdown into 12 individual rule passages, each with its rule ID (e.g., FIN-001), title (e.g., Meals), text content, and a combined full_content field for embedding.

**Why:** Each rule needs to be a separate passage in the vector database so the search can find the most relevant rules for a question.

**How:** Use the given `RULE_ID_PATTERN` regex to find headings like `### **FIN-001 Meals**`. Extract the rule ID (group 1) and title (group 2). The text runs from after the heading to the start of the next heading, with leading/trailing whitespace trimmed. The markdown quote markers (`> `) are already stripped by `clean_markdown()`.

**Test:** The test `test_the_handbook_splits_into_its_12_rules()` checks that 12 rules are returned with valid IDs. The test `test_each_rule_has_its_id_title_and_text()` checks FIN-001 contains "2,500" but not "FIN-003", proving each rule's text stops at the next heading.

### FR2: Search the handbook by semantic similarity
**What:** Given a question, return the TOP_K (5) most relevant handbook passages, ranked by similarity score from 0 (unrelated) to 1 (identical meaning).

**Why:** RAG works by finding the most relevant context. The score tells the desk how confident it can be in the answer.

**How:** Convert the question to a vector using `embed_question()` (Gemini embedding-2 with RETRIEVAL_QUERY task type). Query the Chroma collection with `open_collection()` using cosine distance. Convert Chroma's distance to a similarity score: `score = 1 - distance`, clamped to [0, 1]. Return up to TOP_K passages (fewer if the index is smaller), best first.

**Test:** The test `test_the_closest_rule_comes_first()` checks the best match is first with score > 0.99. The test `test_passages_are_best_first_with_all_their_fields()` checks scores are descending, in [0, 1], and all fields (rule_id, title, text, source, score) are present.

### FR3: Filter citations to verified rule IDs only
**What:** Extract rule IDs that Gemini mentions in its reply, keeping only IDs that the search actually found, in the order the reply first mentions them.

**Why:** Gemini sometimes invents plausible-sounding rule IDs (like FIN-099). Showing made-up IDs as sources would mislead the Finance team and damage trust in the system.

**How:** Use the `RULE_ID` regex (`\b[A-Z]+-\d{3}\b`) to find all uppercase rule IDs in the reply. Check each against the passages list. Keep only those that appear in `passages[i]["rule_id"]`, preserving first-mention order and removing duplicates.

**Test:** The test `test_only_rule_ids_the_search_found_are_kept()` checks FIN-099 is dropped when it's not in passages. The test `test_a_made_up_rule_is_never_shown_as_a_source()` runs the full flow and verifies citations contain only FIN-001, not the made-up FIN-099.

## Guardrails

**G1: No secrets in logs or output**  
The `.env` file contains API keys and must never be opened, printed, or searched. Only staged files are checked for accidental key commits using the given grep command.

**G2: No rule text leakage between passages**  
Each rule's text must stop at the next heading. If FIN-001's text contains "FIN-003", it means the split failed and FIN-001 swallowed the next rule. This would corrupt the search results. The test explicitly checks this.

**G3: No made-up sources**  
A rule ID that doesn't appear in the search results must never reach the citations list. `found_rule_ids()` is the gatekeeper: it's plain Python (no AI call), so it can't hallucinate.

**G4: Score accuracy**  
Scores must be in [0, 1]. A score outside this range would confuse the confidence calculation in `handler.py`, which uses 0.7 as the "verified" threshold. We clamp to handle any floating-point edge cases from Chroma.

**G5: Clear error when index is missing**  
If the index hasn't been built, `search()` must propagate the `FileNotFoundError` from `open_collection()` unchanged. That error message tells the user exactly what to do: "The handbook index is missing. Please run: uv run build_index.py". Catching and hiding this exception would leave the user confused about why search isn't working.

## How Each Requirement Will Be Tested

1. **FR1 tested by:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` check the split produces 12 valid rules with correct boundaries.

2. **FR2 tested by:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` verify search results are ranked, scored correctly, and have all required fields.

3. **FR3 tested by:** `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` check the filter removes made-up IDs.

4. **Integration:** `uv run build_index.py` must report "Rules indexed: 12". Two `ask.py` runs verify FIN-001 appears in citations for the meal question, and FIN-099 never appears as a citation.

5. **Code quality:** `uv run check.py` runs linters and type checks to ensure the code meets project standards.
