from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    youtube_api_key: str
    youtube_channel_handle: str = "@pastorjerryeze"
    supadata_api_key: str = ""


settings = Settings()


if __name__ == "__main__":
    print("youtube_channel_handle:", settings.youtube_channel_handle)
    print("youtube_api_key loaded:", bool(settings.youtube_api_key))
    print("supadata_api_key loaded:", bool(settings.supadata_api_key))

# docker compose run --rm api python -m app.core.settings
