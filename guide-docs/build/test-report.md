# Test Report - Module 2

## Test 1: Unit Tests (pytest)

**Command:** `uv run pytest tests/test_module2.py`

**Result:** All tests passed

**Output:**
```
======================== 6 passed, 1 skipped in 2.72s =========================
```

**Details:**
- 6 tests passed
- 1 test skipped (live test, requires RUN_LIVE=1)
- All unit tests for split_into_rules(), search(), and found_rule_ids() passed

---

## Test 2: Build Index

**Command:** `uv run build_index.py`

**Result:** Success - 12 rules indexed

**Output:**
```
  - Rules indexed: 12
```

**Details:**
- Handbook downloaded and cleaned
- 12 rules extracted from handbook
- Each rule embedded with Gemini
- Index stored in ChromaDB at chroma_data/

---

## Test 3: Meal Limit Question

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** Success - FIN-001 cited correctly

**Output:**
```json
{
  "reply": "Your meal limit depends on your grade, as set out in rule HR-017 and rule FIN-001 (the whole bill limit per meal):\n\n* **Grade 1:** ₹1,500 (FIN-001)\n* **Grade 2:** ₹2,000 (FIN-001)\n* **Grade 3:** ₹2,500 (FIN-001)",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Verification:**
- ✓ Reply mentions FIN-001 and HR-017
- ✓ Citations list shows only FIN-001 (HR-017 not in search results)
- ✓ Confidence level is "verified" with score 0.71

---

## Test 4: Made-up Rule FIN-099

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** Success - No citation for FIN-099

**Output:**
```json
{
  "reply": "The handbook passages provided do not cover rule FIN-099. Please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Verification:**
- ✓ No "citations" field present (no citations shown)
- ✓ Reply correctly states FIN-099 is not covered
- ✓ Confidence level is "unsure" with appropriate note

---

## Test 5: System Checks

**Command:** `uv run check.py`

**Result:** All checks pass (8/8)

**Output:**
```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Analysis:**
- All core functionality checks pass
- LangSmith tracing now configured and working
- All required features work correctly

---

## Summary

All Module 2 success criteria met:

1. ✅ `uv run pytest tests/test_module2.py` - 6 passed, 1 skipped
2. ✅ `uv run build_index.py` - "Rules indexed: 12"
3. ✅ Meal limit question cites FIN-001, citations show only FIN-001
4. ✅ FIN-099 question shows no citation for the made-up rule
5. ✅ `uv run check.py` - All 8 checks pass

The three functions are working correctly:
- `split_into_rules()` - Parses 12 rules from handbook
- `search()` - Returns TOP_K passages with scores 0-1
- `found_rule_ids()` - Filters to only IDs the search found
