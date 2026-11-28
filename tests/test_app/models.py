from uuid import UUID

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from fastapi_template.database.crud.base import MultiBaseCRUD
from fastapi_template.database.models.user import UserORM
from tests.test_app.enums import Role


class ProfileORM(UserORM):
    __abstract__ = True

    uuid: Mapped[UUID] = mapped_column(ForeignKey("users.uuid"), primary_key=True)
    first_name: Mapped[str] = mapped_column()
    last_name: Mapped[str] = mapped_column()


class AdminORM(ProfileORM):
    __mapper_args__ = {
        "polymorphic_identity": Role.admin
    }


class InstructorORM(ProfileORM):
    title: Mapped[str]
    department_uuid: Mapped[UUID]

    __mapper_args__ = {
        "polymorphic_identity": Role.instructor
    }


class StudentORM(ProfileORM):
    student_number: Mapped[int]
    enrollment_year: Mapped[int]
    advisor_uuid: Mapped[UUID]

    __mapper_args__ = {
        "polymorphic_identity": Role.student
    }


profile_crud = MultiBaseCRUD(
    "role",
    {
        Role.admin: AdminORM,
        Role.student: StudentORM,
        Role.instructor: InstructorORM
    }
)