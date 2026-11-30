import json

from sqlalchemy import JSON
from sqlalchemy.orm import Mapped, mapped_column

from fastapi_template.database.models.base import BaseORM
from fastapi_template.utils.validated_strings import UsernameStr
from fastapi_template.utils.enums import SSOMethodName


class UserORM(BaseORM):
    role: Mapped[str] = mapped_column()
    username: Mapped[UsernameStr] = mapped_column(unique=True)
    email: Mapped[str] = mapped_column(unique=True)
    hashed_password: Mapped[str] = mapped_column()
    is_active: Mapped[bool] = mapped_column()

    __mapper_args__ = {
        "polymorphic_on": "role",
        "polymorphic_identity": "user"
    }
