from datetime import datetime, timedelta
from enum import StrEnum, auto
from typing import Any
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from fastapi_template.settings import TokenSettings, EmailTokenSettings, AccessTokenSettings, RefreshTokenSettings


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
    expire: datetime = Field(
        default=datetime.now() + timedelta(minutes=EmailTokenSettings.get_instance().EXPIRE_MINUTES)
    )

    settings: TokenSettings = EmailTokenSettings.get_instance()


class AccessTokenData(TokenData):
    sub: UUID
    expire: datetime = Field(
        default=datetime.now() + timedelta(minutes=AccessTokenSettings.get_instance().EXPIRE_MINUTES)
    )

    settings: TokenSettings = AccessTokenSettings.get_instance()


class RefreshTokenData(TokenData):
    sub: UUID
    expire: datetime = Field(
        default=datetime.now() + timedelta(minutes=RefreshTokenSettings.get_instance().EXPIRE_MINUTES)
    )

    settings: TokenSettings = RefreshTokenSettings.get_instance()


class Token(BaseModel):
    token: str
    role: TokenRole
    type: str = "bearer"