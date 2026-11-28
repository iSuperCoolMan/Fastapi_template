from fastapi_mail import FastMail, MessageSchema, MessageType, ConnectionConfig

from fastapi_template.settings import uris_settings, email_settings, email_token_settings
from fastapi_template.api.schemas.tokens import Token


mail_config = ConnectionConfig(
    MAIL_USERNAME=email_settings.USERNAME,
    MAIL_PASSWORD=email_settings.PASSWORD,
    MAIL_FROM=email_settings.USERNAME,
    MAIL_PORT=email_settings.PORT,
    MAIL_SERVER=email_settings.HOST,
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True
)


def send_verification_email(email_to_recieve: str, token: Token):
    verification_url = f"{uris_settings.BASE_URI}/auth/verify-email?token={token}"

    html = f"""
    <p>Thanks for signing up! Please click the link below to verify your email:</p>
    <a href="{verification_url}">Verify Email</a>
    <p>This link expires in {email_token_settings.EXPIRE_MINUTES} minutes.</p>
    """

    message = MessageSchema(
        subject="FastAPI Email Verification",
        recipients=[email_to_recieve],
        body=html,
        subtype=MessageType.html
    )

    fm = FastMail(mail_config)
    fm.send_message(message)