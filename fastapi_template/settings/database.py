from dataclasses import dataclass

from .base import BaseSettings


@dataclass
class DBSettings(BaseSettings):
    TYPE: str
    DIRECTORY: str

    __URl: str = "/"


    @property
    def URL(self):
        return self.TYPE + ":///" + self.DIRECTORY


db_settings = DBSettings(TYPE="sqlite+aiosqlite", DIRECTORY="tests/database.db")