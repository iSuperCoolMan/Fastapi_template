from uuid import uuid4

import pytest
import asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy import text

from tests.test_app.settings import *
from fastapi_template.api.core.user import get_password_hash
from fastapi_template.database.models.user import UserORM
from tests.created import admin_to_create
from tests.test_app.models import profile_crud, AdminORM, InstructorORM, StudentORM
from tests.test_app.db import get_db
from tests.test_app.enums import Role
from tests.test_app.main import app
from tests.test_app.schemas import UserCreate, Admin, Student, Instructor


@pytest.fixture(scope="session")
def event_loop():
    policy = asyncio.get_event_loop_policy()
    loop = policy.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as ac:
        yield ac


@pytest.fixture(scope="session", autouse=True)
async def manage_test_data():
    await seed_database()

    yield

    await clear_database()


async def get_headers(client, username: str, password: str):
    login_data = {
        "username": username,
        "password": password
    }

    response = await client.post("/user/login", data=login_data)

    assert response.status_code == 200

    tokens = response.json()
    assert len(tokens) == 2
    assert tokens[0]["role"] == "access"
    assert tokens[1]["role"] == "refresh"

    return {"Authorization": f"Bearer {tokens[0]["token"]}"}


async def get_user_data(client, username, password):
    response = await client.get(f"/user/get_by/token", headers=await get_headers(client, username, password))

    assert response.status_code == 200
    assert response.json()["username"] == username

    return response.json()


async def seed_database():
    async for db in get_db():
        await profile_crud.create(db, generate_profile_model(admin_to_create), commit=True)


async def clear_database():
    async for db in get_db():
        tables = [UserORM.__tablename__, AdminORM.__tablename__, InstructorORM.__tablename__, StudentORM.__tablename__]

        for table in tables:
            await db.execute(text(f'DELETE FROM {table};'))

        await db.commit()



def generate_profile_model(profile_create: UserCreate) -> UserCreate:
    data = profile_create.model_dump()
    data["hashed_password"] = get_password_hash(profile_create.password)
    data["uuid"] = uuid4()
    data.pop("password")

    if profile_create.role == Role.admin:
        return Admin(**data)
    elif profile_create.role == Role.student:
        return Student(**data)
    elif profile_create.role == Role.instructor:
        return Instructor(**data)

    raise ValueError
