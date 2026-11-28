from fastapi_template.database.crud.base import BaseCRUD
from fastapi_template.database.models.user import UserORM


user_crud = BaseCRUD(UserORM)



