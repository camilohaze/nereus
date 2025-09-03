
import os, re
SECRET_KEYS = ('API_KEY','JWT_SECRET','WEBHOOK_SECRET','DATABASE_URL','S3_ACCESS_KEY','S3_SECRET_KEY')
MASK='***redacted***'
def sanitize_env_map(d: dict) -> dict:
    s={}
    for k,v in d.items():
        if any(k.endswith(sk) or k==sk for sk in SECRET_KEYS):
            s[k]=MASK
        else:
            s[k]=v
    return s
