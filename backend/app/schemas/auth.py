from pydantic import BaseModel, Field

from app.schemas.user import UserRead


class LoginRequest(BaseModel):
    email: str
    password: str


class FirebaseSignInRequest(BaseModel):
    id_token: str = Field(min_length=1, max_length=4096)


class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserRead
