"""Settings, read from .env.local and from nowhere else."""

from dataclasses import dataclass, field
from pathlib import Path

from dotenv import dotenv_values

ENV_FILE = Path(__file__).resolve().parent.parent / ".env.local"


@dataclass(frozen=True)
class Settings:
    # repr=False keeps the values out of logs and tracebacks.
    profile: str = field(repr=False)
    region: str = field(repr=False)
    model_id: str = field(repr=False)


def load(path: Path = ENV_FILE) -> Settings:
    values = dotenv_values(path)
    names = ("AWS_PROFILE", "AWS_REGION", "BEDROCK_MODEL_ID")
    missing = [name for name in names if not values.get(name)]
    if missing:
        raise SystemExit(f"Set {', '.join(missing)} in .env.local (see env.example).")
    return Settings(*(values[name] for name in names))
