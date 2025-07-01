import re

Error = str


def email_validator(value) -> Error | None:
    if len(value) > 255:
        return "Email too long"

    if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]{2,}$', value):
        return ("Email must be composed of letters, numbers, and symbols @, +, %, _, ., -. "
                "It also must have non-empty local and domain names")

    parts = value.split('@')
    if len(parts[0]) > 64:
        return "Local name too long"

    domains = parts[1].split(".")
    if len(domains) < 2:
        return "Email domain part must contain at least domain and top-level domain"
    for domain in domains:
        if len(domain) == 0:
            return "Email have one or many empty domains"

    return None
