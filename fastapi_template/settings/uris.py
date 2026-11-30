from dataclasses import dataclass

from .base import BaseSettings


@dataclass
class URISettings(BaseSettings):
    START_URI: str
    PREFIX: str

    __BASE_URI: str = "/"


    @property
    def BASE_URI(self):
        return self.START_URI + self.PREFIX