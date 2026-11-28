from abc import ABC
from typing import Union, Annotated, Literal
from uuid import UUID

from pydantic import Field, BaseModel

from fastapi_template.api.schemas.base import FilterModel
from fastapi_template.api.schemas.user import UserCreateGeneric, UserUpdateGeneric, UserGeneric
from tests.test_app.enums import Role


class UserCreate(UserCreateGeneric[Role]): pass

class UserUpdate(UserUpdateGeneric[Role]): pass

class User(UserGeneric[Role]): pass

class UserFilter(UserUpdate, FilterModel): pass

"----------------------------------------------------------------------------------------------------------------------"


class Profile(ABC, BaseModel):
    first_name: str
    last_name: str


class ProfileNull(ABC, BaseModel):
    first_name: str | None = None
    last_name: str | None = None


"----------------------------------------------------------------------------------------------------------------------"


class StudentBase(ABC, BaseModel):
    role: Literal[Role.student] = Role.student
    student_number: int
    enrollment_year: int
    advisor_uuid: UUID


class StudentBaseNull(ABC, BaseModel):
    role: Literal[Role.student] = Role.student
    student_number: int | None = None
    enrollment_year: int | None = None
    advisor_uuid: UUID | None = None


class Student(StudentBase, User, Profile): pass

class StudentCreate(StudentBase, UserCreate, Profile): pass

class StudentUpdate(StudentBaseNull, UserUpdate, ProfileNull): pass

class StudentFilter(StudentBaseNull, UserFilter, ProfileNull): pass

"----------------------------------------------------------------------------------------------------------------------"


class InstructorBase(ABC, BaseModel):
    role: Literal[Role.instructor] = Role.instructor
    title: str
    department_uuid: UUID


class InstructorBaseNull(ABC, BaseModel):
    role: Literal[Role.instructor] = Role.instructor
    title: str | None = None
    department_uuid: UUID | None = None


class Instructor(InstructorBase, User, Profile): pass

class InstructorCreate(InstructorBase, UserCreate, Profile): pass

class InstructorUpdate(InstructorBaseNull, UserUpdate, ProfileNull): pass

class InstructorFilter(InstructorBaseNull, UserFilter, ProfileNull): pass

"----------------------------------------------------------------------------------------------------------------------"


class AdminBase(ABC, BaseModel):
    role: Literal[Role.admin] = Role.admin


class Admin(AdminBase, User, Profile): pass

class AdminCreate(AdminBase, UserCreate, Profile): pass

class AdminUpdate(AdminBase, UserUpdate, ProfileNull): pass

class AdminFilter(AdminBase, UserFilter, ProfileNull): pass

"----------------------------------------------------------------------------------------------------------------------"

ProfileUnion = Union[Admin, Student, Instructor]
ProfileCreateUnion = Union[AdminCreate, StudentCreate, InstructorCreate]
ProfileUpdateUnion = Union[AdminUpdate, StudentUpdate, InstructorUpdate]
ProfileFilterUnion = Union[AdminFilter, StudentFilter, InstructorFilter]

ProfilePayload = Annotated[ProfileUnion, Field(discriminator="role")]
ProfileCreatePayload = Annotated[ProfileCreateUnion, Field(discriminator="role")]
ProfileUpdatePayload = Annotated[ProfileUpdateUnion, Field(discriminator="role")]
ProfileFilterPayload = Annotated[ProfileFilterUnion, Field(discriminator="role")]