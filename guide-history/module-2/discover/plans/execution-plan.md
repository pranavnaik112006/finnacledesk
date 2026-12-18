# Execution Plan - Module 2

## Files to Change

### 1. build_index.py (modify)
**Function:** `split_into_rules(text)`  
**Lines:** Approximately 60-73 (the NotImplementedError body)  
**What:** Parse the cleaned handbook text to extract 12 rules.
- Use the given `RULE_ID_PATTERN` (already defined: `r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*'`) to find all rule headings
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from the end of this heading to the start of the next heading (or end of handbook)
- Strip leading/trailing whitespace from text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts in handbook order

### 2. handbook_search.py (modify)
**Function:** `search(question)`  
**Lines:** Approximately 55-64 (the NotImplementedError body)  
**What:** Return TOP_K (5) closest passages to the question.
- Call `embed_question(question)` to get the question's embedding vector
- Call `open_collection()` to get the Chroma collection
- Query the collection with the embedding vector, requesting TOP_K results
- For each result, calculate score as `max(0, min(1, 1 - distance))`
- Build passage dicts with rule_id, title, text, source (from metadata) and score
- Return list sorted best-first

**Function:** `found_rule_ids(reply, passages)`  
**Lines:** Approximately 67-74 (the NotImplementedError body)  
**What:** Filter rule IDs to those the search found.
- Use the given `RULE_ID` regex (already defined: `r"\b[A-Z]+-\d{3}\b"`) to find all IDs in reply
- Build a set of passage IDs from the passages list
- Keep only IDs that appear in both the reply and the passages
- Preserve first-mention order from reply, with each ID appearing once
- Return filtered list

## Files That Will NOT Change

- `build_index.py`: Everything except `split_into_rules()` body — the download, `clean_markdown()`, `embed_passages()`, `build_index()`, and `main()` are given and work
- `handbook_search.py`: Everything except `search()` and `found_rule_ids()` bodies — `open_collection()` and `embed_question()` are given helpers
- `handler.py`: Module 2 integration code is complete (searches handbook, builds context, calls `found_rule_ids()`, builds citations)
- `gemini_client.py`: Module 1 implementation is complete
- `main.py`, `ask.py`, `check.py`: CLI and server infrastructure
- `ui/`: Web interface
- `tests/test_module2.py`: Locked test file
- `pyproject.toml`: Dependencies already include chromadb==1.5.9
- `.env`: API keys
- `handbook/finance-policy.md`: Saved copy of handbook

## Tests to Write

No new test files needed. All tests are in the locked `tests/test_module2.py`:
- `test_the_handbook_splits_into_its_12_rules()` - validates 12 rules with valid IDs
- `test_each_rule_has_its_id_title_and_text()` - checks FIN-001 structure and boundaries
- `test_the_closest_rule_comes_first()` - verifies search ranking
- `test_passages_are_best_first_with_all_their_fields()` - checks score order and fields
- `test_only_rule_ids_the_search_found_are_kept()` - validates ID filtering
- `test_a_made_up_rule_is_never_shown_as_a_source()` - end-to-end test with handler
- `test_live_the_meal_question_finds_fin_001()` - live test (skipped unless RUN_LIVE=1)

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module2.py` - all tests pass (live skipped)
2. `uv run build_index.py` - builds index, prints "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - no citation for FIN-099
5. `uv run check.py` - all checks pass

## What Will NOT Be Done

- No changes to the embedding model or task types (already correct: RETRIEVAL_DOCUMENT for passages, RETRIEVAL_QUERY for questions)
- No modification of Chroma collection configuration (cosine distance already set)
- No changes to handler's confidence scoring or citation display logic
- No new dependencies or version changes
- No changes to the web UI or chat page route
