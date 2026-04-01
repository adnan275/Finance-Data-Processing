from pydantic_settings import BaseSettings ,SettingsConfigDict 
class Settings (BaseSettings ):
    SECRET_KEY :str ="super-secret-key-change-me-in-production"
    ALGORITHM :str ="HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES :int =60 
    DATABASE_URL :str ="sqlite:///./finance.db"
    model_config =SettingsConfigDict (env_file =".env",env_file_encoding ="utf-8")
settings =Settings ()
