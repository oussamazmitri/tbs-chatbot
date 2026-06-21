import secrets
import numpy as np
def generate_session_token(length= 64):
    return secrets.token_hex(length)
def normalize(v):
    norm = np.linalg.norm(v, axis=1, keepdims=True)
    norm = np.maximum(norm, 1e-12)
    return v / norm

def list_to_text(text):
    if isinstance(text, list):
        full_text = " ".join(text)
        return full_text
    return text