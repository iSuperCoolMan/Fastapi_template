from typing import Generic, TypeVar
from uuid import UUID

from pydantic import EmailStr, ConfigDict, BaseModel

from app.api.schemas.base import UpdateModel
from app.utils.enums import SSOMethodName
from app.utils.validated_strings import UsernameStr, PasswordStr


RoleT = TypeVar("RoleT")


class UserCreateGeneric(BaseModel, Generic[RoleT]):
    username: UsernameStr
    email: EmailStr
    password: PasswordStr
    role: RoleT
    is_active: bool = True
    verified_services: dict[SSOMethodName, bool] = {}


class UserUpdateGeneric(UpdateModel, Generic[RoleT]):
    username: UsernameStr | None = None
    email: EmailStr | None = None
    role: RoleT | None = None
    verified_services: dict[SSOMethodName, bool] | None = None


class UserGeneric(BaseModel, Generic[RoleT]):
    model_config = ConfigDict(from_attributes=True)

    uuid: UUID
    username: UsernameStr
    email: EmailStr
    role: RoleT
    hashed_password: str
    is_active: bool
    verified_services: dict[SSOMethodName, bool]
