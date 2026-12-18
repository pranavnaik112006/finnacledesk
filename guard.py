"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the text (E or e, followed by 3 or 4 digits, as a whole word)
    found_ids = re.findall(r'\b[Ee]\d{3,4}\b', text)
    
    # Normalize asker_id to uppercase for comparison
    asker_upper = asker_id.upper()
    
    # Check if any found ID is not the asker's own
    for found_id in found_ids:
        if found_id.upper() != asker_upper:
            return {
                "title": "Only your own claims",
                "reason": "You can only see your own expense claims. Other employees' claims are private."
            }
    
    # No other employee's ID found
    return None
