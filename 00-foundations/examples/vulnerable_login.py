from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class LoginRequest(BaseModel):
    email: str
    password: str

users = {
    "alice@example.com": {
        "password": "MyPassword123"
    }
}

@app.post("/login")
async def login(data: LoginRequest):
    user = users.get(data.email)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if user["password"] != data.password:
        raise HTTPException(
            status_code=401,
            detail="Incorrect password"
        )

    return {"message": "Login successful"}