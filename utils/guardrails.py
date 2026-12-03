MAX_INPUT_LENGTH = 1500

def validate_user_input(text: str):
    if not text or not text.strip(): return False, "Please enter a question."
    if len(text) > MAX_INPUT_LENGTH: return False, "Your question is too long. Please keep it under 1,500 characters."
    return True, ""
