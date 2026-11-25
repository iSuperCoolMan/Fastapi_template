from enum import StrEnum, auto


class Role(StrEnum):
    admin = auto()
    student = auto()
    instructor = auto()
