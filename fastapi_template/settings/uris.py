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


uris_settings = URISettings(START_URI="http://localhost:8000", PREFIX="/api/v1")