from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Agent Platform"
    debug: bool = True

    database_url: str = "sqlite:///./data/app.db"
    upload_dir: str = "./uploads"

    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"

    # 不同 Agent 用不同的模型和温度
    supervisor_model: str = "deepseek-chat"
    supervisor_temperature: float = 0.3   # 决策需要精确

    document_model: str = "deepseek-chat"
    document_temperature: float = 0.5     # 分析需要平衡

    vision_model: str = "deepseek-chat"
    vision_temperature: float = 0.5

    general_model: str = "deepseek-chat"
    general_temperature: float = 0.7      # 综合报告可以创造性高些

    class Config:
        env_file = ".env"


settings = Settings()
