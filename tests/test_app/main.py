from fastapi import FastAPI

from fastapi_template.settings import uris_settings
from tests.test_app.routers import user_router


app = FastAPI(openapi_prefix=uris_settings.PREFIX)

app.include_router(user_router)