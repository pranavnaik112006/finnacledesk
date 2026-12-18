# Requirements - Module 2: RAG over Finance Handbook

## Goal

Enable FinnacleDesk to answer Finance questions from the company's handbook instead of from Gemini's general knowledge. The desk must show sources the Finance team can verify: only rule IDs that the search actually found, never made-up IDs like FIN-099.

## Functional Requirements

### FR1: Parse handbook into rules
`split_into_rules(text)` extracts 12 rules from the cleaned handbook text. Each rule has:
- `rule_id`: extracted from heading (e.g., "FIN-001")
- `title`: extracted from heading (e.g., "Meals")  
- `text`: content from the end of its heading to the next rule heading, or to the end of the handbook, whitespace trimmed
- `full_content`: formatted as `"{rule_id} {title}\n\n{text}"` for embedding

Sections with no valid rule ID (like the handbook preamble) are skipped. Each rule's text stops at the next rule's heading so rules don't overlap.

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks we get 12 rules with valid IDs.  
**Test:** `test_each_rule_has_its_id_title_and_text()` verifies FIN-001's structure and boundaries.

### FR2: Search for relevant passages
`search(question)` returns the TOP_K (5) most relevant handbook passages. For each passage:
- Embed the question using `embed_question()` with Gemini's embedding model
- Query the Chroma collection with `open_collection()` 
- Convert Chroma's cosine distance to a score: 1 minus the cosine distance, kept between 0 and 1
- Return passages best-first with fields: `rule_id`, `title`, `text`, `source`, `score`

Scores range from 0 (unrelated) to 1 (identical direction in vector space).

**Test:** `test_the_closest_rule_comes_first()` checks the best match (fake FIN-003) ranks first with score > 0.99.  
**Test:** `test_passages_are_best_first_with_all_their_fields()` verifies descending scores, [0,1] range, and required fields.  
**Test:** `test_live_the_meal_question_finds_fin_001()` (skipped unless RUN_LIVE=1) confirms real search finds FIN-001 for "What is my meal limit?".

### FR3: Filter rule IDs to those found
`found_rule_ids(reply, passages)` returns only the rule IDs that:
1. Gemini's reply mentions (using the given RULE_ID pattern for exact, case-sensitive matching)
2. Actually appear in the passages the search returned

Each ID appears once, in the order the reply first mentions it. If the reply names the same rule ID twice, it appears only once. This is plain Python with no AI call. This ensures the desk never cites FIN-099 or other hallucinated IDs.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` confirms FIN-099 is filtered out even though the reply names it.  
**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` checks end-to-end: handler calls search, Gemini replies with FIN-001 and FIN-099, citations show only FIN-001.

## Guardrails

**G1: No API key exposure**  
Never print, log, or return the GEMINI_API_KEY. The key stays in `.env` and is loaded by existing code.  
**How enforced:** We don't modify code that handles keys; we only implement the three parsing/search functions.

**G2: No made-up sources**  
A rule ID that doesn't exist in the handbook or wasn't returned by the search must never appear as a citation.  
**How enforced:** `found_rule_ids()` acts as a filter: it only returns IDs present in the `passages` list. Handler uses this filtered list to build citations.  
**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` directly validates this guardrail.

**G3: Respect locked tests**  
`tests/test_module2.py` is locked and must not be changed. If we want additional tests, create a new file.  
**How enforced:** The workflow forbids editing locked test files.

**G4: Preserve existing functionality**  
Helper functions (`open_collection`, `embed_question`, `download_handbook`, `embed_passages`, `clean_markdown`), the handler's integration code, and all Module 1 features remain unchanged.  
**How enforced:** We only fill the three NotImplementedError bodies; we don't modify function signatures, imports, or surrounding code.

## Success Verification

The module passes when all five criteria show real output:

1. `uv run pytest tests/test_module2.py` - all tests pass (live test skipped)
2. `uv run build_index.py` - prints "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001, no other IDs unless reply mentions them
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - shows no citation for FIN-099
5. `uv run check.py` - all checks pass
