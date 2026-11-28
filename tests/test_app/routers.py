from pydantic import EmailStr

from fastapi_template.api.routers.auth import AuthAPIRouterCRUD
from fastapi_template.api.routers.base import APIRouterCRUD
from tests.test_app.db import get_db
from tests.test_app.depends import require_owner, require_roles, require_profile_activity, hash_password, \
    create_profile_model
from tests.test_app.enums import Role
from tests.test_app.models import profile_crud
from tests.test_app.schemas import ProfilePayload, ProfileUpdatePayload, ProfileFilterPayload, ProfileCreatePayload
from fastapi_template.utils.enums import SSOMethodName
from fastapi_template.utils.field import Field
from fastapi_template.utils.validated_strings import UsernameStr


user_router = AuthAPIRouterCRUD(ProfilePayload, profile_crud, get_db)

require_admin_and_instructor_and_active_profile = [
    require_roles(Role.admin, Role.instructor), require_profile_activity
]

require_owner_by_uuid = require_owner(lambda body: body.uuid)
require_owner_by_uuid_and_active_profile = [require_owner_by_uuid, require_profile_activity]

owner_router = AuthAPIRouterCRUD(ProfilePayload, profile_crud, get_db, prefix="/user")
role_router = APIRouterCRUD(ProfilePayload, profile_crud, get_db, prefix="/users")

user_router.include_router(owner_router)
user_router.include_router(role_router)

"----------------------------------------------------------------------------------------------------------------------"

owner_router.to_login()

owner_router.to_self_update_by_model(
    "/update",
    "update by model",
    ProfileUpdatePayload,
    dependencies=[require_profile_activity]
)

owner_router.to_self_update_by_field(
    "/update/password",
    "update password",
    Field("hashed_password", str),
    value_dependency=hash_password,
    dependencies=[require_profile_activity]
)

owner_router.to_email()
owner_router.to_sso(SSOMethodName.google)
owner_router.to_sso(SSOMethodName.facebook)

owner_router.to_self_update_by_field(
    "/change_activity",
    "change activity (delete/undelete)",
    Field("is_active", bool)
)

"----------------------------------------------------------------------------------------------------------------------"

role_router.to_create(
    "/register",
    "register",
    ProfileCreatePayload,
    create_profile_model,
    require_admin_and_instructor_and_active_profile
)

role_router.to_read_all(
    "/get",
    "get all",
    require_admin_and_instructor_and_active_profile
)

role_router.to_read_filtered(
    "/get/filter",
    "get filtered",
    ProfileFilterPayload,
    dependencies=require_admin_and_instructor_and_active_profile
)

role_router.to_read_by_uuid(
    "/get_by/uuid",
    "get by uuid",
    require_admin_and_instructor_and_active_profile
)

fields = [
    Field("username", UsernameStr),
    Field("email", EmailStr),
    Field("role", Role),
    Field("is_active", bool),
    Field("verified_services", dict[SSOMethodName, bool])
]

for field in fields:
    role_router.to_read_by_field(
        f"/get_by/{field.name}",
        "get by field",
        field,
        dependencies=require_admin_and_instructor_and_active_profile
    )

role_router.to_update_by_model(
    "/update",
    "update by model",
    ProfileUpdatePayload,
    dependencies=require_admin_and_instructor_and_active_profile
)

role_router.to_update_by_field(
    "/update/password",
    "update password",
    Field("hashed_password", str),
    value_dependency=hash_password,
    dependencies=require_admin_and_instructor_and_active_profile
)

role_router.to_update_by_field(
    "/change_activity",
    "change activity (soft delete/undelete)",
    Field("is_active", bool),
    dependencies=require_admin_and_instructor_and_active_profile
)

role_router.to_delete(
    "/delete/hard",
    "hard delete",
    require_admin_and_instructor_and_active_profile
)

