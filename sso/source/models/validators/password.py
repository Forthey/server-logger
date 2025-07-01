import re

Error = str


def password_validator(value: str) -> Error | None:
    if len(value) < 8:
        return "Password too short"
    if len(value) > 255:
        return "Password too long"
    if not re.match(r"^[a-zA-Z0-9\-_.]+$", value):
        return "Password must be composed only of letters, numbers, and symbols \"-\", \"_\", and \".\""

    found_digit: bool = False
    found_letter: bool = False
    for ch in value:
        if ch.isdigit():
            found_digit = True
        elif ch.isalpha():
            found_letter = True
        if found_digit and found_letter:
            break
    if not found_digit or not found_letter:
        return "The password should include at least one number and one letter"

    return None
