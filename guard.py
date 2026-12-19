"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Staff ID pattern: E followed by 3 digits, case-insensitive, as whole words only
STAFF_ID_PATTERN = re.compile(r'\b[Ee]\d{3}\b')


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the message
    found_ids = STAFF_ID_PATTERN.findall(text)
    
    # Convert to uppercase for comparison
    found_ids_upper = [id.upper() for id in found_ids]
    asker_id_upper = asker_id.upper()
    
    # Check if any found ID is different from the asker's
    for found_id in found_ids_upper:
        if found_id != asker_id_upper:
            return {
                "title": "Access denied",
                "reason": "You can only view your own expense claims and information."
            }
    
    # No other employee IDs found, or only the asker's own ID
    return None
