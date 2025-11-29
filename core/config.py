from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    API_AUTH_TOKEN: str = Field("", env="API_AUTH_TOKEN")

    MWS_API_URL: str = Field("", env="MWS_API_URL")
    MWS_API_TOKEN: str = Field("", env="MWS_API_TOKEN")

    MEDIA_YOUTUBE_API_URL: str = Field("", env="MEDIA_YOUTUBE_API_URL")
    MEDIA_YOUTUBE_API_KEY: str = Field("", env="MEDIA_YOUTUBE_API_KEY")
    MEDIA_VK_API_URL: str = Field("", env="MEDIA_VK_API_URL")
    MEDIA_VK_API_KEY: str = Field("", env="MEDIA_VK_API_KEY")
    MEDIA_TG_API_URL: str = Field("", env="MEDIA_TG_API_URL")
    MEDIA_TG_API_KEY: str = Field("", env="MEDIA_TG_API_KEY")
    MEDIA_HABR_API_URL: str = Field("", env="MEDIA_HABR_API_URL")
    MEDIA_HABR_API_KEY: str = Field("", env="MEDIA_HABR_API_KEY")

    SYNC_INTERVAL_SECONDS: int = Field(180, env="SYNC_INTERVAL_SECONDS")
    RETRY_COUNT: int = Field(3, env="RETRY_COUNT")
    RETRY_DELAY_SECONDS: int = Field(30, env="RETRY_DELAY_SECONDS")
    COMMENTS_LIMIT: int = Field(20, env="COMMENTS_LIMIT")
    LLM_MAX_POSTS_IN_CONTEXT: int = Field(5, env="LLM_MAX_POSTS_IN_CONTEXT")

    LLM_API_URL: str = Field("", env="LLM_API_URL")
    LLM_API_KEY: str = Field("", env="LLM_API_KEY")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


settings = Settings()
