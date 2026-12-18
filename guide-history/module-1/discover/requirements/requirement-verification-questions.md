# Requirement Verification Questions - Module 1

## Question 1: Error handling scope
When a Gemini API call fails (network issue, rate limit, server error), what should trigger a retry?

A. Retry on all exceptions  
B. Retry only on specific error codes (503, 429)  
C. Retry on all RuntimeError and subclasses  
D. Other (please describe)

**Recommended: A** - The tests use RuntimeError to simulate failures, and production errors from Google's SDK typically raise exceptions. Catching all exceptions ensures reliability.

[Answer]: A. Retry on all exceptions 

---

## Question 2: Response text extraction
If Gemini returns a response but the text field is empty or missing, what should `call_gemini()` return?

A. Return empty string "" for reply  
B. Raise GeminiAPIError  
C. Return None for reply  
D. Other (please describe)

**Recommended: A** - The docstring says "the answer's text ("" if there is none)", and handler.py already checks for empty replies gracefully.

[Answer]: A. Return empty string "" for reply

---

## Question 3: Duration measurement
Should the duration include only the successful call time, or the total time including all retry attempts?

A. Total time including all retries and waits  
B. Only the final successful call  
C. Average time per attempt  
D. Other (please describe)

**Recommended: A** - The docstring says "the seconds the call took, including any retries", and this matters for understanding real user wait time.

[Answer]: A. Total time including all retries and waits

---

## Question 4: GeminiAPIError message content
When all 3 retry attempts fail, what should the error message contain?

A. Generic message like "AI service unavailable after 3 attempts"  
B. The last exception's message  
C. Count of attempts and last error details  
D. Other (please describe)

**Recommended: A** - The rules say "raise GeminiAPIError with a short message", and handler.py shows this to employees as a friendly message, so keep it generic.

[Answer]: A. Generic message like "AI service unavailable after 3 attempts" 

---

## Assumptions

1. **API key validation:** The code assumes `GEMINI_API_KEY` exists in `.env` - if missing, the genai.Client() call will fail naturally (no explicit validation needed in `call_gemini()`).

2. **Model name:** `MODEL_NAME = "gemini-3.5-flash-lite"` is correct and exists in Gemini's API (as given in the prompt).

3. **LangSmith tracing:** The `@traceable` decorator is already configured correctly and will automatically read the returned `usage_metadata` dict.

4. **Thread safety:** This module doesn't need thread-safe retry logic since each call is independent.

5. **Token count fields:** Gemini's response always includes `usage_metadata` with `prompt_token_count`, `candidates_token_count`, and `total_token_count` (never null).
