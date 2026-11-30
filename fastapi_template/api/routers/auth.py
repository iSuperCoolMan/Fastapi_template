from typing import Annotated, Type, Callable, Any

from fastapi import Depends, BackgroundTasks, HTTPException, status, Request, Body
from sqlalchemy.ext.asyncio import AsyncSession

from fastapi_template.api.core.jwt_token import create_token, oauth2_scheme, revoke_token
from fastapi_template.api.core.user import get_current_user, validate_user_data, get_user_by_email_token
from fastapi_template.api.routers.base import APIRouterCRUD
from fastapi_template.api.schemas.base import UpdateModel
from fastapi_template.api.schemas.tokens import Token, RefreshTokenData, AccessTokenData, TokenRole, EmailTokenData
from fastapi_template.settings import RefreshTokenSettings, AccessTokenSettings, SSOSettings
from fastapi_template.utils.enums import SSOMethodName
from fastapi_template.utils.field import Field


class AuthAPIRouterCRUD(APIRouterCRUD):
    def to_login(self):
        @self.post(
            "/login",
            response_model=list[Token]
        )
        async def login(
                user = Depends(validate_user_data(self.crud, self.db_dependency))
        ):
            refresh_token = create_token(RefreshTokenData(sub=user.uuid))
            access_token = create_token(AccessTokenData(sub=user.uuid))

            return [
                Token(token=access_token, role=TokenRole.access),
                Token(token=refresh_token, role=TokenRole.refresh)
            ]


        @self.get(
            "/refresh", response_model=list[Token]
        )
        async def refresh(
                user = Depends(get_current_user(
                    user_crud=self.crud,
                    db_dependency=self.db_dependency,
                    token_settings=RefreshTokenSettings.get_instance()
                ))
        ):
            refresh_token = create_token(RefreshTokenData(sub=user.uuid))
            access_token = create_token(AccessTokenData(sub=user.uuid))

            return [
                Token(token=access_token, role=TokenRole.access),
                Token(token=refresh_token, role=TokenRole.refresh)
            ]


        @self.get("/exit")
        async def logout(
                background_tasks: BackgroundTasks,
                access_token = Annotated[str, Depends(oauth2_scheme)],
                refresh_token = Annotated[str, Depends(oauth2_scheme)]
        ):
            background_tasks.add_task(revoke_token, access_token)
            background_tasks.add_task(revoke_token, refresh_token)

            return {
                "Message": "Logout successfully"
            }


        @self.get("/get_by/token")
        async def get_by_token(
                user = Depends(get_current_user(
                    user_crud=self.crud,
                    db_dependency=self.db_dependency,
                    token_settings=AccessTokenSettings.get_instance()
                ))
        ):
            return user


    def to_self_update_by_model(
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
        async def self_update_by_model(
                update_data: model = value_parameter,
                db = Depends(self.db_dependency),
                user = Depends(get_current_user(
                    user_crud=self.crud,
                    db_dependency=self.db_dependency,
                    token_settings=AccessTokenSettings.get_instance()
                ))
        ):
            return await self.crud.update_by_model(
                db,
                user,
                update_data=update_data,
                use_empty_fields=update_data.use_empty_fields,
                commit=True
            )


    def to_self_update_by_field(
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
        async def self_update_by_field(
                value: field.type = value_parameter,
                db = Depends(self.db_dependency),
                user = Depends(get_current_user(
                    user_crud=self.crud,
                    db_dependency=self.db_dependency,
                    token_settings=AccessTokenSettings.get_instance()
                ))
        ):
            return await self.crud.update_by_field(
                db,
                user,
                field=field.name,
                value=value,
                commit=True
            )


    def to_email(self):
        @self.get("/send-verification-email")
        async def send_verification_email(
                background_tasks: BackgroundTasks,
                user = Depends(get_current_user(
                    user_crud=self.crud,
                    db_dependency=self.db_dependency,
                    token_settings=AccessTokenSettings.get_instance()
                ))
        ):
            token = create_token(EmailTokenData(sub=user.email))
            background_tasks.add_task(send_verification_email, user.email_settings, token)

            return {"Message": "Email successfully sent!"}


        @self.get("/verify-email")
        async def verify_email(
                db: AsyncSession = Depends(self.db_dependency),
                user = Depends(get_user_by_email_token(
                    user_crud=self.crud,
                    db_dependency=self.db_dependency
                ))
        ):
            if user.is_verified:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email is already verified."
                )

            user.is_verified = True
            await db.commit()

            return {"Message": "Email successfully verified!"}


    def to_sso(self, sso_name: SSOMethodName):
        @self.get(f"/login/{sso_name}")
        async def login():
            sso_data = SSOSettings.get_instance().get_sso_data_by_name(sso_name)

            async with sso_data.method:
                return await sso_data.method.get_login_redirect(params=sso_data.params)


        @self.api_route(f"/callback/{sso_name}", methods=["GET", "POST"])
        async def callback(request: Request):
            sso_data = SSOSettings.get_instance().get_sso_data_by_name(sso_name)

            async with sso_data.method:
                user = await sso_data.method.verify_and_process(request)

            return user