from typing import Any, Optional
import httpx


class ApiExecutor:
    def __init__(self, base_url: Optional[str] = None, default_headers: Optional[dict[str, str]] = None):
        self.base_url = base_url.rstrip("/") if base_url else None
        self.default_headers = default_headers or {}

    def _build_url(self, path: str) -> str:
        if self.base_url and path.startswith("/"):
            return f"{self.base_url}{path}"
        return path

    def request(self, method: str, path: str, *, headers: Optional[dict[str, str]] = None, params: Optional[dict[str, Any]] = None, json: Any = None, data: Any = None, files: Any = None, timeout: float = 30.0) -> dict[str, Any]:
        url = self._build_url(path)
        req_headers = {**self.default_headers, **(headers or {})}
        with httpx.Client(timeout=timeout) as client:
            resp = client.request(method=method.upper(), url=url, headers=req_headers, params=params, json=json, data=data, files=files)
            return {
                "status": resp.status_code,
                "headers": dict(resp.headers),
                "body": self._parse_body(resp),
                "url": str(resp.url),
            }

    @staticmethod
    def _parse_body(resp: httpx.Response):
        content_type = resp.headers.get("content-type", "")
        if "application/json" in content_type:
            try:
                return resp.json()
            except Exception:
                return resp.text
        return resp.text