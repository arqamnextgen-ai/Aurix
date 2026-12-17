"""AURIX Python Client SDK.

Official client library for integrating with the sovereign AURIX AI Platform.
Provides full OpenAI SDK ergonomics with native support for AURIX model families,
zero-trust key verification, and telemetry.
"""

import json
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional, Union

from aurix.sdk.exceptions import (
    APIConnectionError,
    AuthenticationError,
    AurixError,
    InvalidRequestError,
    RateLimitError,
)


class _ResponseWrapper:
    """Convenience attribute-access wrapper for API responses."""
    def __init__(self, data: Dict[str, Any]):
        self._raw = data
        for k, v in data.items():
            if isinstance(v, dict):
                setattr(self, k, _ResponseWrapper(v))
            elif isinstance(v, list):
                setattr(self, k, [_ResponseWrapper(item) if isinstance(item, dict) else item for item in v])
            else:
                setattr(self, k, v)

    def to_dict(self) -> Dict[str, Any]:
        return self._raw

    def __getitem__(self, item: str) -> Any:
        return self._raw[item]

    def __contains__(self, item: str) -> bool:
        return item in self._raw

    def __repr__(self) -> str:
        return json.dumps(self._raw, indent=2)


class _ChatCompletions:
    def __init__(self, client: "Aurix"):
        self._client = client

    def create(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2048,
        stream: bool = False,
        **kwargs: Any,
    ) -> _ResponseWrapper:
        """Creates a chat completion using the requested AURIX model."""
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": stream,
            **kwargs,
        }
        res = self._client._post("/chat/completions", payload)
        return _ResponseWrapper(res)


class _Chat:
    def __init__(self, client: "Aurix"):
        self.completions = _ChatCompletions(client)


class _Models:
    def __init__(self, client: "Aurix"):
        self._client = client

    def list(self) -> _ResponseWrapper:
        """Retrieves eligible models catalog."""
        res = self._client._get("/models")
        return _ResponseWrapper(res)


class _Usage:
    def __init__(self, client: "Aurix"):
        self._client = client

    def get(self) -> _ResponseWrapper:
        """Retrieves current usage and quota telemetry."""
        res = self._client._get("/usage")
        return _ResponseWrapper(res)


class _ApiKeys:
    def __init__(self, client: "Aurix"):
        self._client = client

    def list(self) -> List[_ResponseWrapper]:
        """Lists metadata for all API keys owned by caller."""
        res = self._client._get("/api-keys")
        if isinstance(res, list):
            return [_ResponseWrapper(k) for k in res]
        return [_ResponseWrapper(res)]

    def create(self, name: str = "Default Key", tier: str = "developer_api") -> _ResponseWrapper:
        """Creates a new API key and returns plaintext secret once."""
        res = self._client._post("/api-keys", {"name": name, "tier": tier})
        return _ResponseWrapper(res)

    def revoke(self, key_id: str) -> _ResponseWrapper:
        """Revokes an API key."""
        res = self._client._delete(f"/api-keys/{key_id}")
        return _ResponseWrapper(res)


class Aurix:
    """Primary AURIX API Client."""

    def __init__(
        self,
        api_key: str,
        base_url: str = "http://localhost:8000/v1",
        timeout: float = 30.0,
    ):
        if not api_key:
            raise AuthenticationError("API key must be provided to initialize Aurix client.")

        self.api_key = api_key.strip()
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

        self.chat = _Chat(self)
        self.models = _Models(self)
        self.usage = _Usage(self)
        self.api_keys = _ApiKeys(self)

    def _request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
    ) -> Any:
        url = f"{self.base_url}{endpoint}"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": "aurix-python-sdk/1.0.0",
        }

        body_bytes = json.dumps(data).encode("utf-8") if data is not None else None
        req = urllib.request.Request(url, data=body_bytes, headers=headers, method=method)

        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                resp_bytes = resp.read()
                if not resp_bytes:
                    return {}
                return json.loads(resp_bytes.decode("utf-8"))
        except urllib.error.HTTPError as e:
            raw_err = e.read().decode("utf-8")
            err_msg = raw_err
            err_code = "api_error"
            try:
                parsed = json.loads(raw_err)
                if "error" in parsed and isinstance(parsed["error"], dict):
                    err_msg = parsed["error"].get("message", raw_err)
                    err_code = parsed["error"].get("code", "api_error")
                elif "detail" in parsed:
                    if isinstance(parsed["detail"], dict) and "error" in parsed["detail"]:
                        err_msg = parsed["detail"]["error"].get("message", raw_err)
                        err_code = parsed["detail"]["error"].get("code", "api_error")
                    else:
                        err_msg = str(parsed["detail"])
            except Exception:
                pass

            if e.code == 401:
                raise AuthenticationError(err_msg) from e
            elif e.code == 429:
                retry_after = int(e.headers.get("Retry-After", 60))
                raise RateLimitError(err_msg, retry_after=retry_after) from e
            elif e.code in [400, 404, 422]:
                raise InvalidRequestError(err_msg, status_code=e.code) from e
            else:
                raise AurixError(err_msg, status_code=e.code, error_code=err_code) from e
        except urllib.error.URLError as e:
            raise APIConnectionError(f"Failed to connect to AURIX API at {url}: {e.reason}") from e
        except Exception as e:
            raise AurixError(f"Unexpected SDK error: {str(e)}") from e

    def _get(self, endpoint: str) -> Any:
        return self._request("GET", endpoint)

    def _post(self, endpoint: str, data: Dict[str, Any]) -> Any:
        return self._request("POST", endpoint, data=data)

    def _delete(self, endpoint: str) -> Any:
        return self._request("DELETE", endpoint)
