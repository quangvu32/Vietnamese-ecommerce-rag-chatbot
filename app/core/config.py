from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr
from sqlalchemy.engine import URL
from urllib.parse import parse_qsl

class Settings(BaseSettings):
    db_scheme: str
    db_user: str
    db_password: SecretStr
    db_host: str
    db_port: int
    db_server: str
    db_params: str = ""
    qdrant_url: str
    collection_name: str =  "ecommerce_products"
    ollama_base_url: str
    ollama_model: str
    
    def database_url(self) -> URL:
        return URL.create(
            drivername=self.db_scheme,
            username=self.db_user,
            password=self.db_password.get_secret_value(),
            host=self.db_host,
            port=self.db_port,
            database=self.db_server,
            query=dict(parse_qsl(self.db_params.lstrip("?"))),
        )
    
    model_config = SettingsConfigDict(
        env_file="../../.env",
        env_file_encoding="utf-8",
        extra='ignore'
    )
    
settings = Settings()
print(settings.database_url())