# app/config.py

import os
from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional
from azure.keyvault.secrets import SecretClient
from azure.identity import DefaultAzureCredential
from loguru import logger


class Settings(BaseSettings):
    """Application settings loaded from environment variables and Azure Key Vault"""
    
    # App
    APP_NAME: str = "AI4BI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Key Vault
    AZURE_KEY_VAULT_URL: Optional[str] = None
    
    # Azure OpenAI - Chat
    AZURE_OPENAI_ENDPOINT: Optional[str] = None
    AZURE_OPENAI_API_KEY: Optional[str] = None
    AZURE_OPENAI_API_VERSION: str = "2024-02-15-preview"
    # Mapping .env 'AZURE_OPENAI_DEPLOYMENT_GPT' to this variable or use it directly
    AZURE_OPENAI_DEPLOYMENT_GPT4: str = "ai4bi-gpt4" 
    
    # Azure OpenAI - Embeddings
    AZURE_OPENAI_EMBEDDING_ENDPOINT: Optional[str] = None
    AZURE_OPENAI_EMBEDDING_API_KEY: Optional[str] = None
    AZURE_OPENAI_DEPLOYMENT_EMBEDDING: str = "ai4bi-embeddings"
    
    # Azure AI Search
    AZURE_SEARCH_ENDPOINT: Optional[str] = None
    AZURE_SEARCH_API_KEY: Optional[str] = None
    AZURE_SEARCH_INDEX_NAME: str = "snowflake-schema-index"
    
    # Azure Redis
    REDIS_HOST: Optional[str] = None
    REDIS_PORT: int = 6380
    REDIS_PASSWORD: Optional[str] = None
    REDIS_SSL: bool = True
    
    # Snowflake
    SNOWFLAKE_ACCOUNT: Optional[str] = None
    SNOWFLAKE_USER: Optional[str] = None
    SNOWFLAKE_PASSWORD: Optional[str] = None
    SNOWFLAKE_WAREHOUSE: str = "AI4BI_WH"
    SNOWFLAKE_DATABASE: str = "AI4BI_DB"
    SNOWFLAKE_SCHEMA: str = "SALES"
    SNOWFLAKE_ROLE: str = "ACCOUNTADMIN"
    
    # Cache Settings
    CACHE_TTL_SECONDS: int = 300  # 5 minutes
    MEMORY_TTL_SECONDS: int = 3600  # 1 hour
    MEMORY_MAX_TURNS: int = 5
    
    # Query Settings
    QUERY_TIMEOUT_SECONDS: int = 60
    MAX_RETRIES: int = 3
    MAX_RESULT_ROWS: int = 1000
    
    def model_post_init(self, __context):
        """Load secrets from Key Vault if URL is provided"""
        # Load env variable aliases if present
        if os.environ.get("AZURE_OPENAI_DEPLOYMENT_GPT"):
             self.AZURE_OPENAI_DEPLOYMENT_GPT4 = os.environ.get("AZURE_OPENAI_DEPLOYMENT_GPT")

        # Fallback for embedding creds if not explicitly set but main ones are
        if not self.AZURE_OPENAI_EMBEDDING_ENDPOINT and self.AZURE_OPENAI_ENDPOINT:
            self.AZURE_OPENAI_EMBEDDING_ENDPOINT = self.AZURE_OPENAI_ENDPOINT
        if not self.AZURE_OPENAI_EMBEDDING_API_KEY and self.AZURE_OPENAI_API_KEY:
             self.AZURE_OPENAI_EMBEDDING_API_KEY = self.AZURE_OPENAI_API_KEY

        if self.AZURE_KEY_VAULT_URL:
            try:
                logger.info(f"Loading secrets from Key Vault: {self.AZURE_KEY_VAULT_URL}")
                credential = DefaultAzureCredential()
                client = SecretClient(vault_url=self.AZURE_KEY_VAULT_URL, credential=credential)
                
                # Mapping of KV secret names (hyphenated) to Config names (underscores)
                secret_map = {
                    "azure-openai-key": "AZURE_OPENAI_API_KEY",
                    "azure-openai-embedding-key": "AZURE_OPENAI_EMBEDDING_API_KEY", # Assuming separate key availability
                    "azure-search-key": "AZURE_SEARCH_API_KEY",
                    "redis-password": "REDIS_PASSWORD",
                    "snowflake-password": "SNOWFLAKE_PASSWORD",
                    "snowflake-user": "SNOWFLAKE_USER",
                    "snowflake-account": "SNOWFLAKE_ACCOUNT"
                }
                
                for kv_name, config_name in secret_map.items():
                    try:
                        secret = client.get_secret(kv_name)
                        if secret.value:
                            setattr(self, config_name, secret.value)
                            logger.debug(f"Loaded {config_name} from Key Vault")
                    except Exception as e:
                        logger.warning(f"Could not load secret {kv_name} from Key Vault: {e}")
                        
            except Exception as e:
                logger.error(f"Failed to initialize Key Vault client: {e}")

    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
