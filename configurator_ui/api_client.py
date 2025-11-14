from __future__ import annotations

import os
from typing import Any, Dict

import requests


class ConfigServiceClient:
    """Cliente HTTP para comunicação com a API de configuração."""

    def __init__(self, base_url: str | None = None, timeout: float = 5.0):
        self.base_url = base_url or os.environ.get("CONFIG_API_URL", "http://127.0.0.1:8000")
        self.timeout = timeout

    def _request(self, method: str, path: str, **kwargs: Any) -> requests.Response:
        url = f"{self.base_url.rstrip('/')}{path}"
        try:
            response = requests.request(method, url, timeout=self.timeout, **kwargs)
        except requests.RequestException as exc:
            raise RuntimeError(f"Falha ao comunicar com o serviço de configuração ({url}): {exc}") from exc

        if response.status_code >= 400:
            detail = response.text or response.reason
            raise RuntimeError(f"Erro {response.status_code} ao chamar {url}: {detail}")
        return response

    def healthcheck(self) -> Dict[str, Any]:
        response = self._request("GET", "/health")
        return response.json()

    def fetch_config(self) -> Dict[str, Any]:
        response = self._request("GET", "/config")
        return response.json()

    def update_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        response = self._request("PUT", "/config", json=config)
        return response.json()


