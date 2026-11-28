from datetime import datetime, timedelta
from enum import StrEnum, auto
from typing import Any
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from fastapi_template.settings import access_token_settings, refresh_token_settings, email_token_settings, TokenSettings


class TokenRole(StrEnum):
    access = auto()
    refresh = auto()
    email = auto()


class TokenData(BaseModel):
    sub: Any
    expire: datetime
    settings: TokenSettings


class EmailTokenData(TokenData):
    sub: EmailStr
    expire: datetime = Field(default=datetime.now() + timedelta(minutes=email_token_settings.EXPIRE_MINUTES))
    settings: TokenSettings = email_token_settings


class AccessTokenData(TokenData):
    sub: UUID
    expire: datetime = Field(default=datetime.now() + timedelta(minutes=access_token_settings.EXPIRE_MINUTES))
    settings: TokenSettings = access_token_settings


class RefreshTokenData(TokenData):
    sub: UUID
    expire: datetime = Field(default=datetime.now() + timedelta(minutes=refresh_token_settings.EXPIRE_MINUTES))
    settings: TokenSettings = refresh_token_settings


class Token(BaseModel):
    token: str
    role: TokenRole
    type: str = "bearer"