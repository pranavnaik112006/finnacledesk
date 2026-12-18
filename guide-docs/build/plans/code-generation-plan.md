# Code Generation Plan - Module 2

## Step 1: Implement split_into_rules() in build_index.py
- [x] Find all rule headings using RULE_ID_PATTERN.finditer() on the text
- [x] Convert matches to a list to allow indexing
- [x] Loop through matches with enumeration to get current and next positions
- [x] For each match:
  - [x] Extract rule_id from group(1) and title from group(2)
  - [x] Find text start position (end of current match)
  - [x] Find text end position (start of next match, or end of string if last rule)
  - [x] Extract text slice and strip whitespace
  - [x] Build full_content as f"{rule_id} {title}\n\n{text}"
  - [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the list of rule dicts

## Step 2: Implement search() in handbook_search.py
- [x] Call embed_question(question) to get query embedding vector
- [x] Call open_collection() to get the Chroma collection
- [x] Query collection with:
  - [x] query_embeddings parameter as list containing the embedding
  - [x] n_results parameter set to TOP_K
- [x] Extract distances and metadatas from query results
- [x] Build list of passage dicts by iterating over results:
  - [x] Calculate score as max(0, min(1, 1 - distance))
  - [x] Extract rule_id, title, text, source from metadata
  - [x] Create dict with all fields including score
- [x] Return the list (already in best-first order from Chroma)

## Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Use RULE_ID.findall() to extract all rule IDs from reply text
- [x] Build a set of passage_ids from [p["rule_id"] for p in passages]
- [x] Create empty seen set to track IDs we've already added
- [x] Create empty result list
- [x] Loop through IDs found in reply:
  - [x] Check if ID is in passage_ids and not in seen
  - [x] If both true: append to result and add to seen
- [x] Return the result list

## Step 4: Run tests
- [x] Run uv run pytest tests/test_module2.py
- [x] Verify all tests pass except the live test (which is skipped)
- [x] If any test fails, debug and fix

## Step 5: Build the index
- [x] Run uv run build_index.py
- [x] Verify it completes and prints "Rules indexed: 12"
- [x] Check that chroma_data/ directory is created

## Step 6: Test with real queries
- [x] Run uv run ask.py "What is my meal limit?" --as E012
- [x] Verify response cites FIN-001
- [x] Verify citations list only contains rules mentioned in reply
- [x] Run uv run ask.py "What does rule FIN-099 say?" --as E012
- [x] Verify no citation for FIN-099 appears

## Step 7: Run check.py
- [x] Run uv run check.py
- [x] Verify all checks pass
- [x] If any fail, fix the issue

## Step 8: Write test report
- [x] Document the actual output from each test command
- [x] Quote the pytest summary line
- [x] Quote the "Rules indexed: 12" line from build_index.py
- [x] Quote relevant output from ask.py commands
- [x] Quote check.py results
