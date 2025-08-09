from pathlib import Path
from pydantic import BaseModel
import os


class Settings(BaseModel):
    base_dir: Path = Path(__file__).resolve().parent.parent.parent
    data_dir: Path = base_dir / "data"
    uploads_dir: Path = data_dir / "uploads"
    configs_dir: Path = base_dir / "configs"
    envs_file: Path = configs_dir / "envs.yaml"
    database_url: str = f"sqlite:///{(data_dir / 'autoassure.db').as_posix()}"


settings = Settings()

# Ensure directories exist
settings.data_dir.mkdir(parents=True, exist_ok=True)
settings.uploads_dir.mkdir(parents=True, exist_ok=True)
settings.configs_dir.mkdir(parents=True, exist_ok=True)