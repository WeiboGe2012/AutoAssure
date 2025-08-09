from typing import Any, Optional
import yaml
from ..core.config import settings


class EnvManager:
    def __init__(self):
        if settings.envs_file.exists():
            self._envs: dict[str, Any] = yaml.safe_load(settings.envs_file.read_text()) or {}
        else:
            self._envs = {}

    def get_env(self, name: str) -> dict[str, Any]:
        if name not in self._envs:
            raise ValueError(f"Environment '{name}' not found")
        return self._envs[name]

    def get(self, env_name: str, key: str, default: Optional[Any] = None) -> Any:
        env = self.get_env(env_name)
        return env.get(key, default)