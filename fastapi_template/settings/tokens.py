from dataclasses import dataclass

from fastapi_template.settings import BaseSettings


@dataclass
class TokenSettings(BaseSettings):
    SECRET_KEY: str
    ALGORITHM: str
    EXPIRE_MINUTES: int


@dataclass
class AccessTokenSettings(TokenSettings): pass


@dataclass
class RefreshTokenSettings(TokenSettings): pass


@dataclass
class EmailTokenSettings(TokenSettings): pass