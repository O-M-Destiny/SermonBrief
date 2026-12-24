from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    youtube_api_key: str
    youtube_channel_handle: str = "@pastorjerryeze"
    supadata_api_key: str = ""
    deepseek_api_key: str = ""
    deepseek_model: str = "deepseek-flash"
    caption_start_offset_seconds: float = 1800.0


settings = Settings()


if __name__ == "__main__":
    print("youtube_channel_handle:", settings.youtube_channel_handle)
    print("youtube_api_key loaded:", bool(settings.youtube_api_key))
    print("supadata_api_key loaded:", bool(settings.supadata_api_key))
    print("deepseek_api_key loaded:", bool(settings.deepseek_api_key))
    print("deepseek_model:", settings.deepseek_model)
    print("caption_start_offset_seconds:", settings.caption_start_offset_seconds)

# docker compose run --rm api python -m app.core.settings
