import pytest

from fastapi import status

from fastapi_template.database.crud.user import user_crud
from tests.conftest import get_headers, get_user_data
from tests.created import admin_to_create, student_to_create, student_filter, admin_to_update, \
    student_to_update, admin_new_password, student_new_password, student_to_create2, student_to_create3

from tests.test_app.db import get_db


pytestmark = pytest.mark.asyncio

# =====================================================================================================================
# OWNER_ROUTER TESTS
# =====================================================================================================================


async def test_update_profile_by_model(client):
    headers = await get_headers(client, admin_to_create.username, admin_to_create.password)
    payload = admin_to_update.model_dump()

    response = await client.put("/user/update", json=payload, headers=headers)

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["username"] == admin_to_update.username


async def test_update_password(client):
    headers = await get_headers(client, admin_to_update.username, admin_to_create.password)

    response = await client.put("/user/update/password", json=admin_new_password, headers=headers)

    assert response.status_code == status.HTTP_200_OK


# async def test_confirm_email(client):
#     headers = await get_headers(client, admin_to_update.username, admin_new_password)
#     response = await client.post("/user/send-verification-email", headers=headers)
#
#     assert response.status_code in [status.HTTP_200_OK, status.HTTP_202_ACCEPTED]
#
#
# @pytest.mark.parametrize("sso_provider", ["google", "facebook"])
# async def test_sso_endpoints(client, sso_provider):
#     response = await client.get(f"/user/sso/{sso_provider}")
#
#     assert response.status_code in [status.HTTP_200_OK, status.HTTP_307_TEMPORARY_REDIRECT]


async def test_owner_soft_delete(client):
    headers = await get_headers(client, admin_to_update.username, admin_new_password)
    user_data = await get_user_data(client, admin_to_update.username, admin_new_password)
    response = await client.put(f"/user/change_activity?uuids={user_data["uuid"]}", json=False, headers=headers)

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["is_active"] is False

    response = await client.put(f"/user/change_activity?uuids={user_data["uuid"]}", json=True, headers=headers)

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["is_active"] is True


# =====================================================================================================================
# ROLE_ROUTER TESTS
# =====================================================================================================================


async def test_register_by_admin(client):
    headers = await get_headers(client, admin_to_update.username, admin_new_password)
    payload = student_to_create.model_dump(mode="json")

    response = await client.post("/users/register", json=payload, headers=headers)

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["username"] == student_to_create.username


async def test_register_many_by_admin(client):
    headers = await get_headers(client, admin_to_update.username, admin_new_password)
    payload = [student_to_create2.model_dump(mode="json"), student_to_create3.model_dump(mode="json")]

    response = await client.post("/users/register", json=payload, headers=headers)

    assert response.status_code == status.HTTP_201_CREATED
    assert [
        user for user in response.json()
        if user["username"] == student_to_create2.username or user["username"] == student_to_create3.username
    ]


async def test_get_by_uuid(client):
    headers = await get_headers(client, admin_to_update.username, admin_new_password)

    async for db in get_db():
        user = await user_crud.get_by_field(db, "username", student_to_create.username)

        assert user

        response = await client.get(f"/users/get_by/uuid?uuids={user.uuid}", headers=headers)

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["username"] == student_to_create.username


async def test_get_all_profiles(client):
    headers = await get_headers(client, admin_to_update.username, admin_new_password)
    response = await client.get("/users/get", headers=headers)

    assert response.status_code == status.HTTP_200_OK
    assert isinstance(response.json(), list)
    assert len(response.json()) > 0


async def test_get_filtered_profiles(client):
    headers = await get_headers(client, admin_to_update.username, admin_new_password)
    payload = student_filter.model_dump()

    response = await client.request("QUERY", "/users/get/filter", json=payload, headers=headers)

    print(response.json())

    assert response.status_code == status.HTTP_200_OK
    assert response.json()

    if isinstance(response.json(), list):
        assert [user for user in response.json() if user["username"] == student_filter.username]
    else:
        assert response.json()
        assert response.json()["username"] == student_filter.username


@pytest.mark.parametrize("field_name, field_value", [
    ("username", admin_to_update.username),
    ("email", admin_to_update.email),
    ("role", admin_to_create.role),
    ("is_active", "True"),
])
async def test_get_by_fields(client, field_name, field_value):
    headers = await get_headers(client, admin_to_update.username, admin_new_password)
    response = await client.get(f"/users/get_by/{field_name}?value={field_value}", headers=headers)

    assert response.status_code == status.HTTP_200_OK

    if isinstance(response.json(), list):
        assert [user for user in response.json() if user["username"] == admin_to_update.username]
    else:
        assert response.json()
        assert response.json()["username"] == admin_to_update.username


async def test_admin_update_profile_by_model(client):
    headers = await get_headers(client, admin_to_update.username, admin_new_password)
    user_data = await get_user_data(client, student_to_create.username, student_to_create.password)

    payload = student_to_update.model_dump()

    response = await client.put(f"/users/update?uuids={user_data["uuid"]}", json=payload, headers=headers)

    assert response.status_code == status.HTTP_200_OK

    if isinstance(response.json(), list):
        assert [user for user in response.json() if user["username"] == student_to_update.username]
    else:
        assert response.json()
        assert response.json()["username"] == student_to_update.username


async def test_admin_change_user_password(client):
    headers = await get_headers(client, admin_to_update.username, admin_new_password)
    user_data = await get_user_data(client, student_to_update.username, student_to_create.password)

    response = await client.put(
        f"/users/update/password?uuids={user_data["uuid"]}",
        json=student_new_password,
        headers=headers
    )

    assert response.status_code == status.HTTP_200_OK


async def test_admin_soft_delete(client):
    headers = await get_headers(client, admin_to_update.username, admin_new_password)
    user_data = await get_user_data(client, student_to_update.username, student_new_password)

    response = await client.put(f"/users/change_activity?uuids={user_data["uuid"]}", json=False, headers=headers)
    assert response.status_code == status.HTTP_200_OK


async def test_admin_hard_delete(client):
    headers = await get_headers(client, admin_to_update.username, admin_new_password)
    user_data = await get_user_data(client, student_to_update.username, student_new_password)

    response = await client.delete(f"/users/delete/hard?uuids={user_data["uuid"]}", headers=headers)
    assert response.status_code == status.HTTP_200_OK


# =====================================================================================================================
# SECURITY & PERMISSION TESTS
# =====================================================================================================================

async def test_role_router_forbidden_for_regular_user(client):
    headers = await get_headers(client, admin_to_update.username, admin_new_password)
    payload = student_to_create.model_dump(mode="json")

    response = await client.post("/users/register", json=payload, headers=headers)

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["username"] == student_to_create.username

    headers = await get_headers(client, student_to_create.username, student_to_create.password)
    response = await client.get("/users/get", headers=headers)

    assert response.status_code == status.HTTP_403_FORBIDDEN




