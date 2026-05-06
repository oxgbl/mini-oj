from pydantic import BaseModel, EmailStr


class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    role: str
    avatar_url: str | None = None
    bio: str | None = None

    model_config = {"from_attributes": True}


class UserUpdateRequest(BaseModel):
    avatar_url: str | None = None
    bio: str | None = None
