from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr

from app.schemas.task import Schema, Title


class Login(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr
    password: SecretStr = Field(min_length=8, max_length=128)


class Register(Login):
    name: Title = Field(pattern=r".*\S.*")


class Profile(Schema):
    name: Title


class UserRead(Profile):
    id: int
    role: str
    email: EmailStr


class Tokens(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class Refresh(BaseModel):
    refresh_token: str
