from app.database.crud.base import BaseCRUD
from app.database.models.user import UserORM


user_crud = BaseCRUD(UserORM)



