import secrets

def generate_session_token(length= 64):
    return secrets.token_hex(length)