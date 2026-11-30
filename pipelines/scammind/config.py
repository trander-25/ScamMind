from typing import Literal, Self
from urllib.parse import parse_qs, urlsplit

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", hide_input_in_errors=True)
    database_url: SecretStr = SecretStr("sqlite+pysqlite:///local/scammind.db")
    database_bootstrap_url: SecretStr = SecretStr("")
    deepseek_api_key: SecretStr = SecretStr("")
    partner_api_key: SecretStr = SecretStr("")
    demo_enabled: bool = True
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-flash"
    deepseek_timeout_seconds: int = Field(default=35, ge=1, le=120)
    turn_timeout_seconds: int = Field(default=85, ge=1, le=240)
    request_timeout_seconds: int = Field(default=110, ge=1, le=300)
    request_lease_seconds: int = Field(default=120, ge=1)
    database_timeout_seconds: int = Field(default=5, ge=1, le=30)
    database_pool_size: int = Field(default=3, ge=1, le=10)
    database_max_overflow: int = Field(default=2, ge=0, le=10)
    max_body_bytes: int = Field(default=524288, ge=1024, le=1000000)
    allowed_hosts: list[str] = ["localhost", "127.0.0.1", "testserver"]
    session_secret: SecretStr = SecretStr("")
    session_max_turns: int = 20
    retention_days: int = 7
    llm_max_calls_per_day: int = 2000
    llm_max_daily_estimated_cost_usd: float = 5.0
    live_test_enabled: bool = False
    live_test_max_llm_calls: int = 30
    live_test_max_estimated_cost_usd: float = 0.50
    llm_input_usd_per_million: float = 0.30
    llm_output_usd_per_million: float = 1.20
    llm_max_input_tokens: int = 6000
    llm_max_input_bytes: int = Field(default=262144, ge=4096, le=1000000)
    orchestration_mode: Literal["joint", "sequential"] = "joint"
    llm_joint_max_output_tokens: int = Field(default=2048, ge=512, le=8192)
    llm_max_retries: int = 1
    llm_max_calls_per_turn: int = 3
    llm_intelligence_max_output_tokens: int = Field(default=1536, ge=256, le=4096)
    llm_conversational_max_output_tokens: int = Field(default=512, ge=128, le=2048)
    llm_max_concurrent_requests: int = 6
    rate_limit_user_turns_per_minute: int = 60
    rate_limit_ip_turns_per_minute: int = 600
    rate_limit_backend: Literal["memory", "database"] = "memory"
    rate_limit_max_keys: int = Field(default=20000, ge=100, le=1000000)
    interactive_max_sessions: int = Field(default=96, ge=1, le=10000)
    interactive_cache_seconds: int = Field(default=300, ge=30, le=3600)
    interactive_cache_max_bytes: int = Field(default=67108864, ge=1024, le=1073741824)
    interactive_recent_results: int = Field(default=2, ge=1, le=20)
    interactive_max_running_turns: int = Field(default=6, ge=1, le=32)
    interactive_max_queued_turns: int = Field(default=12, ge=0, le=100)
    interactive_queue_timeout_seconds: int = Field(default=15, ge=1, le=30)
    app_env: Literal["development", "test", "production"] = "development"

    @model_validator(mode="after")
    def validate_runtime(self) -> Self:
        for name in (
            "session_max_turns",
            "retention_days",
            "llm_max_calls_per_day",
            "llm_max_daily_estimated_cost_usd",
            "live_test_max_llm_calls",
            "live_test_max_estimated_cost_usd",
            "llm_input_usd_per_million",
            "llm_output_usd_per_million",
            "llm_max_input_tokens",
            "llm_max_calls_per_turn",
            "llm_max_concurrent_requests",
            "rate_limit_user_turns_per_minute",
            "rate_limit_ip_turns_per_minute",
        ):
            if getattr(self, name) <= 0:
                raise ValueError(f"{name} must be positive")
        if self.llm_max_retries < 0 or self.llm_max_retries > 2:
            raise ValueError("retry count must be between zero and two")
        if self.request_lease_seconds <= self.turn_timeout_seconds + 10:
            raise ValueError("request lease must exceed turn timeout by at least 10 seconds")
        if self.request_timeout_seconds < self.turn_timeout_seconds + 10:
            raise ValueError("HTTP deadline must exceed the turn deadline by at least 10 seconds")
        if self.app_env == "production":
            if not self.deepseek_base_url.startswith("https://"):
                raise ValueError("production AI endpoint requires HTTPS")
            parsed = urlsplit(self.database_url.get_secret_value())
            if not parsed.scheme.startswith("postgresql") or parse_qs(parsed.query).get(
                "sslmode"
            ) != ["verify-full"]:
                raise ValueError("production requires PostgreSQL and TLS verify-full")
            if not self.deepseek_api_key.get_secret_value():
                raise ValueError("production requires a real AI key")
            if len(self.session_secret.get_secret_value()) < 32:
                raise ValueError("production requires SESSION_SECRET with at least 32 characters")
            if "*" in self.allowed_hosts:
                raise ValueError("production requires explicit allowed hosts")
        return self
