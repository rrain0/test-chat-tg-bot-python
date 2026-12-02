import re


def validate_user_to_signup_username(username: str):
    # Check username len (from 4 to 32 characters)
    if not (4 <= len(username) <= 32):
        raise ValueError("Username length must be in range 4..32")

    if not bool(re.fullmatch(r"^[a-z][a-z0-9_]*$", username)):
        raise ValueError("Username must be of pattern '^[a-z][a-z0-9_]*$'")
