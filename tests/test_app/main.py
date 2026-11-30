from fastapi import FastAPI

from fastapi_template.settings import URISettings
from tests.test_app.routers import user_router


app = FastAPI(openapi_prefix=URISettings.get_instance().PREFIX)

app.include_router(user_router)