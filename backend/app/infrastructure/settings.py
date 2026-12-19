"""Environment configuration (technical design §11, PB-03).

Read from environment variables. Locally Docker Compose fills them from
``.env``; in Azure they come from Key Vault (PB-23). Business-rule numbers
are not configuration: they live in ``app.domain.policy``.
"""

import os
from collections.abc import Mapping
from dataclasses import dataclass, field

ENVIRONMENTS = {"local", "test", "dev"}


@dataclass(frozen=True, slots=True)
class Settings:
    # repr=False: the URL contains the database password and must never end up
    # in a log line or traceback.
    database_url: str = field(repr=False)
    environment: str = "local"

    def __post_init__(self) -> None:
        if not self.database_url.startswith(("postgresql://", "postgresql+")):
            raise ValueError("DATABASE_URL must be a PostgreSQL URL")
        if self.environment not in ENVIRONMENTS:
            raise ValueError(f"APP_ENV must be one of {sorted(ENVIRONMENTS)}")

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> "Settings":
        env = os.environ if env is None else env
        url = env.get("DATABASE_URL", "").strip()
        if not url:
            raise ValueError("DATABASE_URL is not set")
        return cls(database_url=url, environment=env.get("APP_ENV", "local").strip())
