from pydantic_settings import BaseSettings, SettingsConfigDict

class ServerSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8')

    main_db_host: str
    main_db_port: int
    main_db_connect: bool
    main_db_name: str
    main_db_username: str
    main_db_password: str