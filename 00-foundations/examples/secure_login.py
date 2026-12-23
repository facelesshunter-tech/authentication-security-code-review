from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from pwdlib import PasswordHash

app = FastAPI()

password_hasher = PasswordHash.recommended()

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

users = {
    "alice@example.com": {
        "password_hash": password_hasher.hash("MyPassword123")
    }
}

DUMMY_PASSWORD_HASH = password_hasher.hash("DummyPassword123")

@app.post("/login")
def login(data: LoginRequest):
    user = users.get(data.email)

    password_hash = (
        user["password_hash"] if user else DUMMY_PASSWORD_HASH
    )

    password_is_valid = password_hasher.verify(
        data.password,
        password_hash
    )

    if not user or not password_is_valid:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    return {"message": "Login successful"}