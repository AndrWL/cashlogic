from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr

class Config(BaseSettings):
    OPENAI_API_KEY: SecretStr
    GROQ_API_KEY: SecretStr
    GEMINI_API_KEY: SecretStr
    MONO_TOKEN: SecretStr
    POSTGRES_USER: str
    POSTGRES_PASSWORD: SecretStr
    POSTGRES_DB: str
    model_config = SettingsConfigDict(env_file=".env", hide_input_in_errors=True)


config = Config()