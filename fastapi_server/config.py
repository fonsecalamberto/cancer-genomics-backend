from pydantic_settings import BaseSettings, SettingsConfigDict

class ServerSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8')

    main_db_host: str
    main_db_port: int
    main_db_connect: bool
    main_db_name: str
    main_db_username: str
    main_db_password: str

    oidc_discovery_url: str
    oidc_client_id: str
    oidc_client_secret: str
    oidc_issuer: str
    oidc_auth_url: str
    oidc_token_url: str
    oidc_public_key: str
    session_secret_key: str

    api_host: str
    api_port: int