from uuid import uuid4

from tests.test_app.enums import Role
from tests.test_app.schemas import AdminCreate, AdminUpdate, StudentCreate, StudentFilter, StudentUpdate

admin_to_create = AdminCreate(
    first_name="admin",
    last_name="admin",
    username="admin",
    email="admin@test.com",
    password="testtest",
    role=Role.admin.value
)

admin_to_update = AdminUpdate(
    username="admin2",
    email="admin2@test.com"
)

admin_new_password = "new_password"

student_to_create = StudentCreate(
    first_name="student",
    last_name="student",
    username="student",
    email="student@test.com",
    password="testtesttest",
    role=Role.student.value,
    student_number=1,
    enrollment_year=2026,
    advisor_uuid=uuid4()
)

student_to_create2 = StudentCreate(
    first_name="student2",
    last_name="student2",
    username="student2",
    email="student2@test.com",
    password="testtesttest",
    role=Role.student.value,
    student_number=2,
    enrollment_year=2026,
    advisor_uuid=uuid4()
)

student_to_create3 = StudentCreate(
    first_name="student3",
    last_name="student3",
    username="student3",
    email="student3@test.com",
    password="testtesttest",
    role=Role.student.value,
    student_number=3,
    enrollment_year=2026,
    advisor_uuid=uuid4()
)

student_filter = StudentFilter(
    role=Role.student.value,
    username=student_to_create.username
)

student_new_password = "new_password"

student_to_update = StudentUpdate(
    username="student1",
    email="student1@test.com"
)