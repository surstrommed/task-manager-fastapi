from pydantic_settings import BaseSettings
from pydantic import ConfigDict
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseSettings):
    DATABASE_URL: str
    DATABASE_TEST_URL: str | None = None
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REDIS_URL: str
    REDIS_TEST_URL: str | None = None

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        if os.getenv("TESTING") == "1":
            if self.DATABASE_TEST_URL:
                self.DATABASE_URL = self.DATABASE_TEST_URL
            if self.REDIS_TEST_URL:
                self.REDIS_URL = self.REDIS_TEST_URL

    model_config = ConfigDict(env_file=".env", case_sensitive=True)

settings = Settings()
