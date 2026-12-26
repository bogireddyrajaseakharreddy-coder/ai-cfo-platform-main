from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI CFO API"
    app_version: str = "0.2.0"

    database_host: str
    database_port: int
    database_name: str
    database_user: str
    database_password: SecretStr

    # Signs login tokens. No default, so the API will not start without one.
    jwt_secret_key: SecretStr = Field(min_length=32)

    # The web app address that may call this API from a browser.
    web_origin: str = "http://localhost:3000"

    # Optional. Without a key the assistant answers "not set up".
    gemini_api_key: SecretStr = SecretStr("")
    gemini_model: str = "gemini-2.5-flash"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
