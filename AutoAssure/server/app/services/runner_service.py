from __future__ import annotations
from typing import Any
from pathlib import Path

from .env_manager import EnvManager
from .api_executor import ApiExecutor
from .web_executor import WebExecutor
from .app_executor import AppExecutor
from .db_utils import execute_sql


class RunnerService:
    def __init__(self):
        self.env_manager = EnvManager()

    def run_flow(self, flow: dict[str, Any]) -> dict[str, Any]:
        env_name = flow.get("env")
        if not env_name:
            raise ValueError("Flow missing 'env'")
        env = self.env_manager.get_env(env_name)

        report: dict[str, Any] = {"env": env_name, "steps": []}

        api_base = env.get("api_base")
        api_headers = env.get("api_headers", {})
        api = ApiExecutor(base_url=api_base, default_headers=api_headers)

        web = None
        app = None

        for step in flow.get("steps", []):
            step_type = step.get("type")
            if step_type == "api":
                method = step["method"]
                path = step["path"]
                data = step.get("data")
                params = step.get("params")
                headers = step.get("headers")
                files = None
                if step.get("files"):
                    files = {}
                    for field, file_path in step["files"].items():
                        files[field] = open(Path(file_path), "rb")
                resp = api.request(method, path, headers=headers, params=params, json=step.get("json"), data=data, files=files)
                # Close opened files
                if files:
                    for f in files.values():
                        try:
                            f.close()
                        except Exception:
                            pass
                report["steps"].append({"type": "api", "request": {"method": method, "path": path}, "response": resp})
            elif step_type == "web":
                if web is None:
                    web = WebExecutor(browser=env.get("web_browser", "chromium"), headless=env.get("web_headless", True))
                results = web.run_steps(step.get("actions", []))
                report["steps"].append({"type": "web", "results": results})
            elif step_type == "app":
                if app is None:
                    app = AppExecutor(server_url=env["appium_server"], desired_caps=env["app_caps"])
                results = app.run_steps(step.get("actions", []))
                report["steps"].append({"type": "app", "results": results})
            elif step_type == "db":
                dsn = env.get("db_dsn")
                if not dsn:
                    raise ValueError("db_dsn missing in env")
                sql = step["sql"]
                params = step.get("params")
                rows = execute_sql(dsn, sql, params)
                report["steps"].append({"type": "db", "rows": rows})
            elif step_type == "wait":
                import time
                seconds = float(step.get("seconds", 1))
                time.sleep(seconds)
                report["steps"].append({"type": "wait", "seconds": seconds})
            elif step_type == "file_upload":
                # Use API executor to upload file
                path = step.get("path", "/api/files/upload")
                files = {}
                for field, file_path in step["files"].items():
                    files[field] = open(Path(file_path), "rb")
                resp = api.request("POST", path, files=files)
                for f in files.values():
                    try:
                        f.close()
                    except Exception:
                        pass
                report["steps"].append({"type": "file_upload", "response": resp})
            else:
                report["steps"].append({"type": step_type, "error": f"Unknown step type: {step_type}"})
        return report