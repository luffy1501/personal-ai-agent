# backend/app/api/auth.py
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, field_validator
from jose import JWTError, jwt
from datetime import datetime, timedelta
from app.memory.user_store import create_user, authenticate_user, get_user_by_id
from app.config import JWT_SECRET

router = APIRouter(prefix="/auth", tags=["Auth"])
security = HTTPBearer()

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_DAYS = 30  # long-lived token for personal tool


#  Pydantic schemas 

class RegisterRequest(BaseModel):
    username: str
    password: str
    display_name: str = ""

    @field_validator("username")
    @classmethod
    def username_valid(cls, v):
        v = v.strip()
        if len(v) < 3:
            raise ValueError("Username must be at least 3 characters.")
        # Allow letters, numbers, and common email/username characters
        allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-.@+")
        if not all(c in allowed for c in v):
            raise ValueError("Username may only contain letters, numbers, and _ - . @ +")
        return v

    @field_validator("password")
    @classmethod
    def password_valid(cls, v):
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters.")
        return v


class LoginRequest(BaseModel):
    username: str
    password: str


#  JWT helpers 

def _create_token(user_id: str, username: str) -> str:
    expire = datetime.utcnow() + timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    payload = {
        "sub": user_id,
        "username": username,
        "exp": expire,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=ALGORITHM)


def _decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token.")


#  Dependency: get current user from Bearer token 

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    payload = _decode_token(credentials.credentials)
    user = get_user_by_id(payload["sub"])
    if not user:
        raise HTTPException(status_code=401, detail="User not found.")
    return user


#  Endpoints 

@router.post("/register")
def register(body: RegisterRequest):
    try:
        user = create_user(body.username, body.password, body.display_name)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))

    token = _create_token(user["user_id"], user["username"])
    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": user["user_id"],
        "username": user["username"],
        "display_name": user["display_name"],
    }


@router.post("/login")
def login(body: LoginRequest):
    user = authenticate_user(body.username, body.password)
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect username or password.")

    token = _create_token(user["user_id"], user["username"])
    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": user["user_id"],
        "username": user["username"],
        "display_name": user["display_name"],
    }


@router.get("/me")
def me(current_user: dict = Depends(get_current_user)):
    return current_user
