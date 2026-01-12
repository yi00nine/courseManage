import os
from typing import List, Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "course"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api"

    # MySQL settings
    MYSQL_SERVER: str = os.getenv("MYSQL_SERVER", "localhost")
    MYSQL_PORT: int = int(os.getenv("MYSQL_PORT", "3306"))
    MYSQL_USER: str = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD: str = os.getenv("MYSQL_PASSWORD", "123")
    MYSQL_DATABASE: str = os.getenv("MYSQL_DATABASE", "contract_check")
    SQLALCHEMY_DATABASE_URI: Optional[str] = None
    USER_NAME: str = os.getenv("USER_NAME", "admin")
    USER_PASSWORD: str = os.getenv("USER_PASSWORD", "admin")
    TEST_TOKEN: str = os.getenv("TEST_TOKEN", "admin")

    @property
    def get_database_url(self) -> str:
        return (
            f"mysql+mysqlconnector://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}"
            f"@{self.MYSQL_SERVER}:{self.MYSQL_PORT}/{self.MYSQL_DATABASE}"
        )

    
    class Config:
        env_file = ".env"


settings = Settings()
