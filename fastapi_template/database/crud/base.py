from abc import ABC, abstractmethod
from enum import StrEnum
from typing import Any, Generic, TypeVar
from uuid import UUID

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from fastapi_template.database.models.base import BaseORM


TBaseORM = TypeVar("TBaseORM", bound=BaseORM)


class CRUD(ABC):
    @abstractmethod
    async def create(
            self,
            db: AsyncSession,
            *to_create: BaseModel,
            commit: bool = False
    ) -> TBaseORM | list[TBaseORM]: pass

    @abstractmethod
    async def get_all(self, db: AsyncSession) -> list[TBaseORM]: pass

    @abstractmethod
    async def get_by_uuid(self, db: AsyncSession, *uuids: UUID) -> TBaseORM | None: pass

    @abstractmethod
    async def get_filtered(
            self,
            db: AsyncSession,
            filters: BaseModel,
            get_many: bool = False,
            use_empty_fields: bool = False
    ) -> list[TBaseORM] | TBaseORM | None: pass

    @abstractmethod
    async def get_by_field(
            self,
            db: AsyncSession,
            field_name: str,
            value: Any,
            get_many: bool = False
    ) -> list[TBaseORM] | TBaseORM | None: pass

    @abstractmethod
    async def update_by_model(
            self,
            db: AsyncSession,
            *to_update: list[BaseORM],
            update_data: BaseModel,
            use_empty_fields: bool = False,
            commit: bool = False
    ) -> list[TBaseORM] | TBaseORM: pass

    @abstractmethod
    async def update_by_field(
            self,
            db: AsyncSession,
            *to_update: list[BaseORM],
            field: str,
            value: Any,
            commit: bool = False
    ) -> list[TBaseORM] | TBaseORM: pass

    @abstractmethod
    async def delete(self, db: AsyncSession, *to_delete: list[BaseORM], commit: bool = False) -> None: pass


class BaseCRUD(CRUD, Generic[TBaseORM]):
    model: type[TBaseORM]


    def __init__(self, model):
        self.model = model


    async def create(
            self,
            db: AsyncSession,
            *to_create: BaseModel,
            commit: bool = False
    ) -> TBaseORM | list[TBaseORM]:
        instancies = []

        for data in to_create:
            instance = self.model(**data.model_dump())
            db.add(instance)
            instancies.append(instance)

        if commit:
            await db.commit()
        else:
            await db.flush()

        for instance in instancies:
            await db.refresh(instance)

        if len(instancies) > 1:
            return instancies
        else:
            return instancies[0]


    async def get_all(self, db: AsyncSession) -> list[TBaseORM]:
        query = select(self.model)
        result = await db.execute(query)
        return result.scalars().all()


    async def get_by_uuid(self, db: AsyncSession, *uuids: UUID) -> TBaseORM | None:
        instancies = []

        for uuid in uuids:
            instancies.append(await db.get(self.model, uuid))

        if len(instancies) > 1:
            return instancies
        else:
            return instancies[0]


    async def get_filtered(
            self,
            db: AsyncSession,
            filters: BaseModel,
            get_many: bool = False,
            use_empty_fields: bool = False
    ) -> list[TBaseORM] | TBaseORM | None:
        filter_dict = filters.model_dump(exclude_unset=True, exclude_none=not use_empty_fields)

        statement = select(self.model).filter_by(**filter_dict)
        scalars = await db.scalars(statement)

        if get_many:
            return scalars.all()
        else:
            return scalars.one_or_none()


    async def get_by_field(
            self,
            db: AsyncSession,
            field_name: str,
            value: Any,
            get_many: bool = False,
    ) -> list[TBaseORM] | TBaseORM | None:
        statement = select(self.model).where(getattr(self.model, field_name) == value)
        scalars = await db.scalars(statement)

        if get_many:
            return scalars.all()
        else:
            return scalars.one_or_none()


    async def update_by_model(
            self,
            db: AsyncSession,
            *to_update: list[BaseORM],
            update_data: BaseModel,
            use_empty_fields: bool = False,
            commit: bool = False
    ) -> list[TBaseORM] | TBaseORM:
        instancies = []

        update_fields_dict = update_data.model_dump(exclude_unset=True, exclude_none=not use_empty_fields)

        for instance in to_update:
            for key, value in update_fields_dict.items():
                setattr(instance, key, value)

            instancies.append(instance)

        if commit:
            await db.commit()
        else:
            await db.flush()

        for instance in to_update:
            await db.refresh(instance)

        if len(instancies) > 1:
            return instancies
        else:
            return instancies[0]


    async def update_by_field(
            self,
            db: AsyncSession,
            *to_update: list[BaseORM],
            field: str,
            value: Any,
            commit: bool = False
    ) -> list[TBaseORM] | TBaseORM:
        instancies = []

        for instance in to_update:
            setattr(instance, field, value)
            instancies.append(instance)

        if commit:
            await db.commit()
        else:
            await db.flush()

        for instance in to_update:
            await db.refresh(instance)

        if len(instancies) > 1:
            return instancies
        else:
            return instancies[0]


    async def delete(self, db: AsyncSession, *to_delete: list[BaseORM], commit: bool = False) -> None:
        for instance in to_delete:
            await db.delete(instance)

        if commit:
            await db.commit()
        else:
            await db.flush()


class MultiBaseCRUD(CRUD):
    _cruds_map: dict[StrEnum: BaseCRUD[BaseORM]]

    polymorph_field: str


    def __init__(self, polymorph_field: str, field_to_orm_map: dict[StrEnum: BaseORM]):
        self.polymorph_field = polymorph_field

        self._cruds_map = {key: BaseCRUD(value) for key, value in field_to_orm_map.items()}


    async def create(
            self,
            db: AsyncSession,
            *to_create: BaseModel,
            commit: bool = False
    ) -> TBaseORM | list[TBaseORM]:
        print(f"---{to_create}---\n")

        crud_map: dict[BaseCRUD[TBaseORM]: list[BaseModel]] = {crud: [] for crud in self._cruds_map.values()}

        print(f"---{crud_map}---\n")

        for data in to_create:
            print(f"---{data}---\n")
            polymorph_field = getattr(data, self.polymorph_field)
            crud = self._cruds_map.get(polymorph_field)
            crud_map[crud].append(data)

        instancies = []

        for crud, values in crud_map.items():
            if not values:
                continue

            new_instances = await crud.create(db, *values)

            if isinstance(new_instances, list):
                instancies.extend(new_instances)
            else:
                instancies.append(new_instances)

        if commit:
            await db.commit()
        else:
            await db.flush()

        for instance in instancies:
            await db.refresh(instance)

        if len(instancies) > 1:
            return instancies
        else:
            return instancies[0]


    async def get_all(self, db: AsyncSession) -> list[TBaseORM]:
        instancies = []

        for crud in self._cruds_map.values():
            instancies.extend(await crud.get_all(db))

        return instancies


    async def get_by_uuid(self, db: AsyncSession, *uuids: UUID) -> TBaseORM | None:
        for crud in self._cruds_map.values():
            instance = await crud.get_by_uuid(db, *uuids)

            if instance:
                return instance

        return None


    async def get_filtered(
            self,
            db: AsyncSession,
            filter: BaseModel,
            get_many: bool = False,
            use_empty_fields: bool = False
    ) -> list[TBaseORM]:
        polymorph_value = getattr(filter, self.polymorph_field)

        if polymorph_value:
            crud = self._cruds_map.get(polymorph_value)
            return await crud.get_filtered(db, filter, use_empty_fields)

        instancies = []

        for crud in self._cruds_map.values():
            new_instancies = await crud.get_filtered(db, filter, get_many=True, use_empty_fields=use_empty_fields)
            instancies.extend(new_instancies)

        if not instancies:
            return None
        elif len(instancies) == 1:
            return instancies[0]
        else:
            return instancies


    async def get_by_field(
            self,
            db: AsyncSession,
            field_name: str,
            value: Any,
            get_many: bool = False
    ) -> list[TBaseORM] | TBaseORM | None:
        if field_name == self.polymorph_field:
            crud = self._cruds_map.get(value)
            return await crud.get_by_field(db, field_name, value)

        instancies = []

        for crud in self._cruds_map.values():
            new_instancies = await crud.get_by_field(db, field_name, value, get_many=True)
            instancies.extend(new_instancies)

        if not instancies:
            return None
        elif len(instancies) == 1:
            return instancies[0]
        else:
            return instancies


    async def update_by_model(
            self,
            db: AsyncSession,
            *to_update: list[BaseORM],
            update_data: BaseModel,
            use_empty_fields: bool = False,
            commit: bool = False
    ) -> list[TBaseORM] | TBaseORM:
        crud_map: dict[BaseCRUD[TBaseORM]: list[BaseModel]] = {crud: [] for crud in self._cruds_map.values()}

        for data in to_update:
            polymorph_value = getattr(data, self.polymorph_field)
            crud = self._cruds_map.get(polymorph_value)
            crud_map[crud].append(data)

        instancies = []

        for crud, values in crud_map.items():
            if not values:
                continue

            new_instances = await crud.update_by_model(
                db,
                *values,
                update_data=update_data,
                use_empty_fields=use_empty_fields
            )

            if isinstance(new_instances, list):
                instancies.extend(new_instances)
            else:
                instancies.append(new_instances)

        if commit:
            await db.commit()
        else:
            await db.flush()

        for instance in instancies:
            await db.refresh(instance)

        if len(instancies) > 1:
            return instancies
        else:
            return instancies[0]


    async def update_by_field(
            self,
            db: AsyncSession,
            *to_update: BaseORM,
            field: str,
            value: Any,
            commit: bool = False
    ) -> list[TBaseORM] | TBaseORM:
        crud_map: dict[BaseCRUD[TBaseORM]: list[BaseModel]] = {crud: [] for crud in self._cruds_map.values()}

        for data in to_update:
            polymorph_value = getattr(data, self.polymorph_field)
            crud = self._cruds_map.get(polymorph_value)
            crud_map[crud].append(data)

        instancies = []

        for crud, values in crud_map.items():
            if not values:
                continue

            new_instances = await crud.update_by_field(db, *values, field=field, value=value)

            if isinstance(new_instances, list):
                instancies.extend(new_instances)
            else:
                instancies.append(new_instances)

        if commit:
            await db.commit()
        else:
            await db.flush()

        for instance in instancies:
            await db.refresh(instance)

        if len(instancies) > 1:
            return instancies
        else:
            return instancies[0]


    async def delete(self, db: AsyncSession, *to_delete: list[BaseORM], commit: bool = False) -> None:
        for instance in to_delete:
            await db.delete(instance)

        if commit:
            await db.commit()
        else:
            await db.flush()

