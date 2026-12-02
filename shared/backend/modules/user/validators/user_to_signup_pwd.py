import re


def validate_user_to_signup_pwd(pwd: str):
    # Check username len (from 8 to 100 characters)
    if not (8 <= len(pwd) <= 100):
        raise ValueError("Password length must be in range 8..100")

    # Checking password complexity.
    # It must have at least one letter and one digit.
    has_digit = re.search(r"\d", pwd)
    has_nondigit = re.search(r"\D", pwd)
    if not (has_nondigit and has_digit):
        raise ValueError("Password must contain digits and non-digits")
