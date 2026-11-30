from fastapi_template.settings import DBSettings, AccessTokenSettings, RefreshTokenSettings, EmailTokenSettings, \
    URISettings
from fastapi_template.settings.base import EnvField

DBSettings(TYPE="sqlite+aiosqlite", DIRECTORY="tests/database.db")

RefreshTokenSettings(
    SECRET_KEY=EnvField("REFRESH_TOKEN_SECRET_KEY"),
    ALGORITHM=EnvField("REFRESH_TOKEN_ALGORITHM"),
    EXPIRE_MINUTES=7*1440
)

AccessTokenSettings(
    SECRET_KEY=EnvField("ACCESS_TOKEN_SECRET_KEY"),
    ALGORITHM=EnvField("ACCESS_TOKEN_ALGORITHM"),
    EXPIRE_MINUTES=30
)

EmailTokenSettings(
    SECRET_KEY=EnvField("EMAIL_TOKEN_SECRET_KEY"),
    ALGORITHM=EnvField("EMAIL_TOKEN_ALGORITHM"),
    EXPIRE_MINUTES=20
)

URISettings(START_URI="http://localhost:8000", PREFIX="/api/v1")
