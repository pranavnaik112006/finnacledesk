# Execution Plan - Module 1

## Files to Change

### gemini_client.py (modify)
Replace the body of `call_gemini(message_text, system_instruction)` function (currently raises NotImplementedError) with:
1. Create Gemini client with API key from environment
2. Set up retry decorator with tenacity
3. Call Gemini API with the message and system instruction
4. Extract token counts from usage_metadata and map field names
5. Calculate duration including retries
6. Return formatted dict with reply, usage_metadata, and duration

**Lines to change:** Only the function body (lines ~40-52), keeping the `@traceable` decorator and function signature unchanged.

## Files That Will NOT Change

- `handler.py` - already calls `call_gemini()` and handles `GeminiAPIError` correctly
- `main.py` - web server routes are complete
- `ask.py` - CLI tool is complete  
- `check.py` - validation script is complete
- `ui/` directory - web interface files are complete
- `tests/test_module1.py` - locked test file, no modifications
- `pyproject.toml` - dependencies already listed
- `.env` - API keys already configured by student

## Tests to Write

No new test files needed. All tests exist in `tests/test_module1.py`:
- `test_it_returns_the_answer()` - verifies reply text
- `test_it_returns_the_real_token_counts()` - verifies token count mapping
- `test_it_sends_the_question_and_the_instruction()` - verifies API call parameters
- `test_it_reports_how_long_the_call_took()` - verifies duration measurement
- `test_a_failure_is_retried()` - verifies retry on failure
- `test_it_gives_up_after_three_attempts()` - verifies 3-attempt limit
- `test_live_gemini_answers()` - live test (skipped by default)

## Verification Steps

After implementation:
1. Run `uv run pytest tests/test_module1.py` - all 6 tests pass (live test skipped)
2. Run `uv run ask.py "What is FinnacleDesk?" --as E012` - prints reply with real tokens
3. Run `uv run check.py` - all 7 checks pass
4. Test POST /api/chat endpoint using FastAPI TestClient in check.py

## What We Will NOT Do

- Not adding logging statements (the `@traceable` decorator already traces calls)
- Not validating API key existence (genai.Client will fail naturally if missing)
- Not handling missing usage_metadata specially (requirements say read directly)
- Not modifying retry parameters beyond what's specified (3 attempts, 1s then 2s waits)
- Not adding new dependencies (tenacity, google-genai already in pyproject.toml)
- Not creating extra test files (all tests are in the locked test file)
