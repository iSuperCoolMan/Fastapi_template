from typing import Callable, Any
from uuid import UUID, uuid4

from fastapi import HTTPException, status
from fastapi.params import Depends, Body
from pydantic import BaseModel

from fastapi_template.api.core.user import get_current_user, get_password_hash
from fastapi_template.database.crud.user import user_crud
from fastapi_template.database.models.user import UserORM
from fastapi_template.settings import AccessTokenSettings
from tests.test_app.db import get_db
from tests.test_app.enums import Role
from tests.test_app.schemas import User, ProfileCreatePayload
from tests.test_app.utils import model_map


def create_profile_model(payload: ProfileCreatePayload | list[ProfileCreatePayload]):
    items = payload if isinstance(payload, list) else [payload]
    validated_items = []

    for item in items:
        data_dict = item.model_dump()
        data_dict["hashed_password"] = get_password_hash(data_dict.pop("password"))
        data_dict["uuid"] = uuid4()

        model = model_map.get(item.role)

        if not model:
            raise HTTPException(status_code=400, detail="Unsupported role")

        try:
            validated_items.append(model(**data_dict))
        except Exception as e:
            raise HTTPException(status_code=422, detail=f"Validation error: {e}")

    return validated_items


def require_owner(get_target_uuid_from_body: Callable[[Any], UUID]):
    async def dependency(
            body_data: BaseModel,
            current_user: UserORM = Depends(get_current_user(user_crud, AccessTokenSettings.get_instance(), get_db))
    ):
        try:
            target_user_uuid = get_target_uuid_from_body(body_data)
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Can not get user_uuid from body."
            )

        if current_user.uuid != target_user_uuid:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User is not owner."
            )

        return current_user

    return dependency


def require_roles(*suitable_roles: list[Role]):
    async def dependency(user: User = Depends(get_current_user(user_crud, AccessTokenSettings.get_instance(), get_db))):
        if user.role not in suitable_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="У вас недостаточно прав для выполнения этого действия."
            )
        return user

    return dependency


def require_profile_activity(
        user: User = Depends(get_current_user(user_crud, AccessTokenSettings.get_instance(), get_db))
):
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Профиль удалён. Сначала восстановите его."
        )


def hash_password(password: str = Body()):
    return get_password_hash(password)