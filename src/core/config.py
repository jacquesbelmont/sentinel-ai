"""Configurações centralizadas da aplicação usando Pydantic Settings."""

from functools import lru_cache
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configurações da aplicação carregadas de variáveis de ambiente."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = Field(default="sentinel-ai", description="Nome da aplicação")
    app_env: str = Field(default="development", description="Ambiente (dev/staging/prod)")
    app_debug: bool = Field(default=True, description="Modo debug")
    app_version: str = Field(default="0.1.0", description="Versão da aplicação")

    # API
    api_host: str = Field(default="0.0.0.0", description="Host da API")
    api_port: int = Field(default=8000, description="Porta da API")
    api_workers: int = Field(default=4, description="Número de workers")

    # Database
    postgres_host: str = Field(default="localhost", description="Host do PostgreSQL")
    postgres_port: int = Field(default=5432, description="Porta do PostgreSQL")
    postgres_db: str = Field(default="sentinel_ai", description="Nome do banco")
    postgres_user: str = Field(default="sentinel_user", description="Usuário do banco")
    postgres_password: str = Field(default="sentinel_pass", description="Senha do banco")

    @property
    def database_url(self) -> str:
        """Constrói a URL do banco de dados."""
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    # Vector Database - Weaviate
    weaviate_host: str = Field(default="localhost", description="Host do Weaviate")
    weaviate_port: int = Field(default=8080, description="Porta do Weaviate")

    @property
    def weaviate_url(self) -> str:
        """Constrói a URL do Weaviate."""
        return f"http://{self.weaviate_host}:{self.weaviate_port}"

    # AI/LLM - Anthropic
    anthropic_api_key: str = Field(..., description="Chave da API Anthropic")
    anthropic_model: str = Field(
        default="claude-sonnet-4-20250514", description="Modelo do Claude"
    )
    anthropic_max_tokens: int = Field(default=4096, description="Máximo de tokens")
    anthropic_temperature: float = Field(default=0.0, description="Temperature")

    # RAG - Cohere
    cohere_api_key: str = Field(..., description="Chave da API Cohere")

    # Observability - LangSmith
    langsmith_api_key: str = Field(default="", description="Chave da API LangSmith")
    langsmith_project: str = Field(default="sentinel-ai", description="Projeto LangSmith")
    langchain_tracing_v2: bool = Field(default=False, description="Habilitar tracing")

    # Monitoring - Sentry
    sentry_dsn: str = Field(default="", description="DSN do Sentry")
    sentry_environment: str = Field(default="development", description="Ambiente Sentry")
    sentry_traces_sample_rate: float = Field(default=1.0, description="Taxa de amostragem")

    # Security
    secret_key: str = Field(..., description="Chave secreta para JWT")
    algorithm: str = Field(default="HS256", description="Algoritmo de criptografia")
    access_token_expire_minutes: int = Field(default=30, description="Tempo de expiração")

    # CORS
    cors_origins: List[str] = Field(
        default=["http://localhost:3000"], description="Origens permitidas"
    )

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: str | List[str]) -> List[str]:
        """Parse CORS origins de string ou lista."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v

    # Rate Limiting
    rate_limit_per_minute: int = Field(default=60, description="Limite por minuto")
    rate_limit_per_hour: int = Field(default=1000, description="Limite por hora")

    # Document Processing
    max_upload_size_mb: int = Field(default=50, description="Tamanho máximo de upload")
    allowed_document_types: List[str] = Field(
        default=["application/pdf"], description="Tipos de documento permitidos"
    )

    # Agent Configuration
    agent_max_iterations: int = Field(default=10, description="Máximo de iterações")
    agent_timeout_seconds: int = Field(default=300, description="Timeout em segundos")
    agent_retry_attempts: int = Field(default=3, description="Tentativas de retry")

    # Costs & Limits
    max_tokens_per_document: int = Field(default=8000, description="Máximo de tokens")
    target_cost_per_document: float = Field(default=0.50, description="Custo alvo")
    alert_cost_threshold: float = Field(default=1.00, description="Threshold de alerta")


@lru_cache
def get_settings() -> Settings:
    """Retorna instância única (singleton) das configurações."""
    return Settings()
