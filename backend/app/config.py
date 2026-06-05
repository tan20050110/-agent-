from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Agent Platform"
    debug: bool = True

    database_url: str = "sqlite:///./data/app.db"
    upload_dir: str = "./uploads"

    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"

    class Config:
        env_file = ".env"


settings = Settings()
