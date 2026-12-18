# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting a rule's text from the handbook, should the text include the rule's own heading (e.g., "### FIN-001 Meals")?

A. Yes, include the heading in the text field  
B. No, text starts after the heading and runs until the next heading  
C. Include it in full_content but not in text  
D. Other (please describe)

**Recommended:** B - The docstring says "text runs from the end of its heading", and full_content already includes the heading as "{rule_id} {title}\n\n{text}".

[Answer]: B. No, text starts after the heading and runs until the next heading

---

## Question 2: Whitespace in extracted text
Should we preserve all original whitespace and blank lines in a rule's text, or clean it up?

A. Preserve all whitespace exactly as in the handbook  
B. Strip leading/trailing whitespace, keep internal structure  
C. Normalize all whitespace to single spaces  
D. Other (please describe)

**Recommended:** B - The docstring says "with spaces trimmed", which typically means trim the edges but keep the internal structure for readability.

[Answer]: B. Strip leading/trailing whitespace, keep internal structure  

---

## Question 3: Score range enforcement
When converting Chroma's cosine distance to a score (1 - distance), should we clamp the result to [0, 1]?

A. Yes, always clamp: max(0, min(1, 1 - distance))  
B. No, let it go negative or above 1 if the math produces that  
C. Raise an error if the score falls outside [0, 1]  
D. Other (please describe)

**Recommended:** A - The task says "kept between 0 and 1", and test asserts "all(0.0 <= s <= 1.0 for s in scores)". Clamping handles floating-point edge cases.

[Answer]: A. Yes, always clamp: max(0, min(1, 1 - distance))

---

## Question 4: Rule ID extraction from reply
When finding rule IDs in Gemini's reply, should we match them case-sensitively?

A. Yes, only uppercase letters (FIN-001, not fin-001)  
B. No, case-insensitive matching  
C. Normalize both reply and IDs to uppercase before matching  
D. Other (please describe)

**Recommended:** A - The RULE_ID pattern is `[A-Z]+-\d{3}` (uppercase only), and the handbook uses uppercase consistently.

[Answer]: A. Yes, only uppercase letters (FIN-001, not fin-001)  

---

## Question 5: Order of found_rule_ids result
"In the order the reply first names them" - if a reply says "FIN-001 and FIN-003, see also FIN-001 again", what order?

A. ["FIN-001", "FIN-003"] - each ID appears once, in first-mention order  
B. ["FIN-001", "FIN-003", "FIN-001"] - all occurrences in order  
C. ["FIN-001", "FIN-001", "FIN-003"] - preserve duplicates but not necessarily order  
D. Other (please describe)

**Recommended:** A - "the order the reply first names them" implies each ID once, and handler.py treats it as a set (checks membership, doesn't use duplicates).

[Answer]: A. ["FIN-001", "FIN-003"] - each ID appears once, in first-mention order  

---

## Question 6: Handling malformed handbook sections
If the handbook has text before the first rule heading, should we skip it or raise an error?

A. Skip it silently, return only the 12 rules  
B. Raise an error so the index isn't built from bad data  
C. Include it as a rule with id "UNKNOWN"  
D. Other (please describe)

**Recommended:** A - The test expects exactly 12 rules, and the preamble text isn't a rule. Skipping it matches the test's expectation.

[Answer]: A. Skip it silently, return only the 12 rules

---

## Assumptions

1. **Chroma collection configuration**: The collection uses cosine distance (as confirmed in build_index.py: `metadata={"hnsw:space": "cosine"}`), so distances are in [0, 2] range.

2. **TOP_K availability**: The handbook has 12 rules, so TOP_K=5 will always return 5 results for any valid query.

3. **Rule ID uniqueness**: Each rule ID appears exactly once in the handbook, so split_into_rules won't have duplicates.

4. **Embedding model consistency**: Both `embed_passages()` (in build_index.py) and `embed_question()` (in handbook_search.py) use the same model (gemini-embedding-2) with appropriate task types (RETRIEVAL_DOCUMENT and RETRIEVAL_QUERY), ensuring vector space compatibility.

5. **Empty query handling**: The code assumes `search()` receives a non-empty question string; handler.py already checks for empty messages.

6. **No partial rule IDs**: A string like "FIN-01" or "FIN-0001" won't match the pattern `[A-Z]+-\d{3}` (exactly 3 digits), so only valid IDs are extracted.
