import secrets
import numpy as np
def generate_session_token(length= 64):
    return secrets.token_hex(length)
def normalize(v):
    norm = np.linalg.norm(v,axis = 1, keepdims = True)
    return v/norm