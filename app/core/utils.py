import secrets
import string

ALPHANUM = string.ascii_letters + string.digits

def generate_shortcode(length: int = 7) -> str:
    return ''.join(secrets.choice(ALPHANUM) for _ in range(length))
