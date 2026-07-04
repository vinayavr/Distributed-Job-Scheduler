from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

password = "Password@123"

hashed = hash_password(password)

print(verify_password(password, hashed))

token = create_access_token("vinaya")

print(token)

payload = decode_access_token(token)

print(payload)