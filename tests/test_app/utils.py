from typing import Type

from tests.test_app.enums import Role
from tests.test_app.schemas import Instructor, Admin, Student, ProfileCreatePayload, User


model_map: dict[Role, Type[User]] = {
    Role.instructor: Instructor,
    Role.admin: Admin,
    Role.student: Student
}