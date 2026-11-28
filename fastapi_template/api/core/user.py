from typing import Callable, Any, Annotated
from uuid import UUID

import bcrypt
from fastapi import HTTPException, status, Depends
from fastapi.security import OAuth2PasswordRequestForm

from fastapi_template.api.core.jwt_token import decode_token, oauth2_scheme
from fastapi_template.database.crud.base import BaseCRUD
from fastapi_template.database.models.user import UserORM
from fastapi_template.settings import TokenSettings, email_token_settings


def get_password_hash(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed: str) -> bool:
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed.encode("utf-8"),
    )


def get_current_user(
        user_crud: BaseCRUD[UserORM],
        token_settings: TokenSettings,
        db_dependency: Callable[..., Any]
) -> UserORM:
    async def dependency(token: Annotated[str, Depends(oauth2_scheme)], db = Depends(db_dependency)):
        user_uuid = UUID(decode_token(token, token_settings).sub)
        user = await user_crud.get_by_uuid(db, user_uuid)

        if user is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

        return user

    return dependency


def validate_user_data(user_crud: BaseCRUD[UserORM], db_dependency: Callable[..., Any]):
    async def dependency(db = Depends(db_dependency), data: OAuth2PasswordRequestForm = Depends()):
        if "@" in data.username:
            user = await user_crud.get_by_field(db, "email", data.username)
        else:
            user = await user_crud.get_by_field(db, "username", data.username)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username",
            )

        if not verify_password(data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid password",
            )

        return user

    return dependency


def get_user_by_email_token(user_crud: BaseCRUD[UserORM], db_dependency: Callable[..., Any]):
    async def dependency(email_token: str, db = Depends(db_dependency)):
        email = decode_token(email_token, email_token_settings).sub
        user = await user_crud.get_by_field(db, "email", email)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        return user

    return dependency