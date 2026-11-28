from dataclasses import dataclass
from typing import Any


@dataclass
class Field:
    name: str
    type: type[Any]