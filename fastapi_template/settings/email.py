from dataclasses import dataclass

from .base import BaseSettings


@dataclass
class EmailSettings(BaseSettings):
    HOST: str
    PORT: int
    USERNAME: str
    PASSWORD: str