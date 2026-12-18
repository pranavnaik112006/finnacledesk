# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to connect FinnacleDesk to Google's Gemini AI model. The function must reliably deliver answers with accurate token counts (which determine cost), retrying automatically when Gemini is busy.

## Functional Requirements

**FR1: AI Model Communication** - Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with model=MODEL_NAME, contents=message_text, and config=types.GenerateContentConfig(system_instruction=system_instruction). Test: `test_it_sends_the_question_and_the_instruction()` verifies correct parameters.

**FR2: Accurate Token Reporting** - Map token counts from response.usage_metadata: prompt_token_count → input_tokens, candidates_token_count → output_tokens, total_token_count → total_tokens. Never estimate - LangSmith calculates cost from these. No special handling if usage_metadata is missing (read them directly). Test: `test_it_returns_the_real_token_counts()` checks all three counts.

**FR3: Automatic Retry with Backoff** - Retry on any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them (tenacity's stop_after_attempt(3) and wait_exponential(multiplier=1, min=1, max=4)). After 3 failures, raise GeminiAPIError with short message like "Failed to reach Gemini after 3 attempts". No extra logging - @traceable already traces calls. Tests: `test_a_failure_is_retried()` and `test_it_gives_up_after_three_attempts()`.

**FR4: Response Formatting** - Return dict with reply (response.text or empty string if Gemini returns no text), usage_metadata (dict with mapped token counts), and duration (total time including retries and waits, as docstring says). Tests: `test_it_returns_the_answer()` and `test_it_reports_how_long_the_call_took()`.

## Guardrails

**G1: API Key Security** - Key is read only from GEMINI_API_KEY environment variable. Nothing logs the key or the settings. Never printed or written to files. Enforcement: code uses os.getenv() only, finish checklist runs key-leak check on staged files.

**G2: Preserve Tracing** - The @traceable decorator line stays unchanged so LangSmith records each call with its tokens and cost. Enforcement: checklist verifies @traceable line is unmodified.

**G3: Respect Given Code** - Only gemini_client.py body of call_gemini() changes. The imports, MODEL_NAME, GeminiAPIError class, @traceable decorator, and all other files stay as-is. Enforcement: checklist confirms only gemini_client.py modified, tests unchanged.

## Testing Strategy

Unit tests in tests/test_module1.py use a fake Gemini client (no API key needed) to verify all requirements. The live test (marked @pytest.mark.live) is skipped by default. After code passes tests, run `uv run ask.py` with real Gemini to verify end-to-end, then `uv run check.py` to verify full system integration including handler.py and POST /api/chat endpoint.
