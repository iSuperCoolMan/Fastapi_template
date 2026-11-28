from typing import Type, Callable, Any
from uuid import UUID

from fastapi import APIRouter, Depends, status, Query, Body
from pydantic import BaseModel

from fastapi_template.api.schemas.base import FilterModel, UpdateModel
from fastapi_template.database.crud.base import CRUD
from fastapi_template.utils.field import Field


class APIRouterCRUD(APIRouter):
    response_model: Type[BaseModel]
    crud: CRUD
    db_dependency: Callable[..., Any]


    def __init__(
            self,
            response_model: Type[BaseModel],
            crud: CRUD,
            db_dependency: Callable[..., Any],
            *args,
            **kwargs
    ):
        super().__init__(*args, **kwargs)
        self.response_model = response_model
        self.crud = crud
        self.db_dependency = db_dependency


    def to_create(
            self,
            path: str,
            endpoint_name: str,
            model: Type[BaseModel],
            value_dependency: Callable[..., Any] = None,
            dependencies: list[Callable[..., Any]] = None
    ):
        if dependencies:
            dependencies = [Depends(dependency) for dependency in dependencies]

        value_parameter = Depends(value_dependency) if value_dependency else Body(...)


        @self.post(
            path,
            response_model=list[self.response_model] | self.response_model,
            status_code=status.HTTP_201_CREATED,
            dependencies=dependencies,
            name=endpoint_name
        )
        async def create(
                data: model = value_parameter,
                db = Depends(self.db_dependency)
        ):
            x = await self.crud.create(db, data, commit=True)
            return x


    def to_read_all(
            self,
            path: str,
            endpoint_name: str,
            dependencies: list[Callable[..., Any]] = None,
    ):
        if dependencies:
            dependencies = [Depends(dependency) for dependency in dependencies]


        @self.get(
            path,
            response_model=list[self.response_model],
            status_code=status.HTTP_200_OK,
            dependencies=dependencies,
            name=endpoint_name
        )
        async def get_all(db = Depends(self.db_dependency)):
            return await self.crud.get_all(db)


    def to_read_by_uuid(
            self,
            path: str,
            endpoint_name: str,
            dependencies: list[Callable[..., Any]] = None
    ):
        if dependencies:
            dependencies = [Depends(dependency) for dependency in dependencies]


        @self.get(
            path + "/{uuid}",
            response_model=self.response_model,
            status_code=status.HTTP_200_OK,
            dependencies=dependencies,
            name=endpoint_name
        )
        async def get_by_uuid(uuid: UUID, db = Depends(self.db_dependency)):
            return await self.crud.get_by_uuid(db, uuid)


    def to_read_filtered(
            self,
            path: str,
            endpoint_name: str,
            filter_model: FilterModel,
            dependencies: list[Callable[..., Any]] = None,
    ):
        if dependencies:
            dependencies = [Depends(dependency) for dependency in dependencies]


        @self.api_route(
            path,
            methods=["QUERY"],
            response_model=list[self.response_model] | self.response_model | None,
            status_code=status.HTTP_200_OK,
            dependencies=dependencies,
            name=endpoint_name
        )
        async def get_filtered(
                filter_data: filter_model,
                db = Depends(self.db_dependency)
        ):
            return await self.crud.get_filtered(
                db,
                filter_data,
                filter_data.use_empty_fields,
                filter_data.get_many
            )


    def to_read_by_field(
            self,
            path: str,
            endpoint_name: str,
            field: Field,
            dependencies: list[Callable[..., Any]] = None,
    ):
        if dependencies:
            dependencies = [Depends(dependency) for dependency in dependencies]


        @self.get(
            path,
            response_model=list[self.response_model] | self.response_model | None,
            status_code=status.HTTP_200_OK,
            dependencies=dependencies,
            name=endpoint_name
        )
        async def get_by_field(
                value: field.type,
                get_many: bool = True,
                db = Depends(self.db_dependency)
        ):
            return await self.crud.get_by_field(db, field.name, value, get_many)


    def to_update_by_model(
            self,
            path: str,
            endpoint_name: str,
            model: Type[UpdateModel],
            value_dependency: Callable[..., Any] = None,
            dependencies: list[Callable[..., Any]] = None
    ):
        if dependencies:
            dependencies = [Depends(dependency) for dependency in dependencies]

        value_parameter = Depends(value_dependency) if value_dependency else Body(...)


        @self.put(
            path,
            response_model=self.response_model,
            status_code=status.HTTP_200_OK,
            dependencies=dependencies,
            name=endpoint_name
        )
        async def update_by_model(
                update_data: model = value_parameter,
                uuids: list[UUID] = Query(...),
                db = Depends(self.db_dependency)
        ):
            to_update = []

            for uuid in uuids:
                to_update.append(await self.crud.get_by_uuid(db, uuid))

            return await self.crud.update_by_model(
                db,
                *to_update,
                update_data=update_data,
                use_empty_fields=update_data.use_empty_fields,
                commit=True
            )


    def to_update_by_field(
            self,
            path: str,
            endpoint_name: str,
            field: Field,
            value_dependency: Callable[..., Any] = None,
            dependencies: list[Callable[..., Any]] = None
    ):
        if dependencies:
            dependencies = [Depends(dependency) for dependency in dependencies]

        value_parameter = Depends(value_dependency) if value_dependency else Body(...)


        @self.put(
            path,
            response_model=list[self.response_model] | self.response_model,
            status_code=status.HTTP_200_OK,
            dependencies=dependencies,
            name=endpoint_name
        )
        async def update_by_field(
                value: field.type = value_parameter,
                uuids: list[UUID] = Query(...),
                db = Depends(self.db_dependency)
        ):
            to_update = []

            for uuid in uuids:
                to_update.append(await self.crud.get_by_uuid(db, uuid))

            return await self.crud.update_by_field(
                db,
                *to_update,
                field=field.name,
                value=value,
                commit=True
            )


    def to_delete(
            self,
            path: str,
            endpoint_name: str,
            dependencies: list[Callable[..., Any]] = None
    ):
        if dependencies:
            dependencies = [Depends(dependency) for dependency in dependencies]


        @self.delete(
            path,
            status_code=status.HTTP_200_OK,
            dependencies=dependencies,
            name=endpoint_name
        )
        async def delete(
                uuids: list[UUID] = Query(...),
                db = Depends(self.db_dependency),
        ):
            to_delete = []

            for uuid in uuids:
                to_delete.append(await self.crud.get_by_uuid(db, uuid))

            await self.crud.delete(
                db,
                *to_delete,
                commit=True
            )



