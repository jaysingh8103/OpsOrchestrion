"""Application configuration management."""

from typing import Literal
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "OpsOrchestrion"
    app_version: str = "0.1.0"
    environment: Literal["development", "staging", "production"] = "development"
    debug: bool = False
    log_level: str = "INFO"

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_secret_key: str = Field(..., min_length=32)

    # n8n Integration
    n8n_webhook_url: str
    n8n_api_key: str
    n8n_base_url: str

    # CrewAI
    openai_api_key: str
    openai_model: str = "gpt-4"
    crew_verbose: bool = True

    # Database
    database_url: str
    database_pool_size: int = 10
    database_max_overflow: int = 20

    # Redis
    redis_url: str = "redis://localhost:6379/0"
    redis_ttl: int = 3600

    # Risk Policy
    risk_auto_execute_threshold: int = 30
    risk_require_approval_threshold: int = 70
    risk_block_threshold: int = 90

    # Jenkins
    jenkins_url: str | None = None
    jenkins_user: str | None = None
    jenkins_token: str | None = None

    # GitHub
    github_token: str | None = None
    github_api_url: str = "https://api.github.com"

    # Docker
    docker_registry_url: str = "docker.io"
    docker_registry_user: str | None = None
    docker_registry_password: str | None = None

    # Kubernetes
    kubeconfig_path: str | None = None
    k8s_namespace: str = "default"

    # Slack
    slack_webhook_url: str | None = None
    slack_channel: str = "#devops-alerts"

    # Monitoring
    prometheus_port: int = 9090
    metrics_enabled: bool = True

    # Memory Store
    memory_backend: Literal["redis", "postgres"] = "redis"
    memory_retention_days: int = 90

    @property
    def is_production(self) -> bool:
        """Check if running in production."""
        return self.environment == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development."""
        return self.environment == "development"


# Global settings instance
settings = Settings()
