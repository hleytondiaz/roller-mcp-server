import asyncio
import os
import time

import httpx

REFRESH_MARGIN_SECONDS = 300


class RollerAuthError(Exception):
    pass


class RollerClient:
    def __init__(self, base_url: str, client_id: str, client_secret: str):
        self._client_id = client_id
        self._client_secret = client_secret
        self._http = httpx.AsyncClient(base_url=base_url, timeout=30.0)
        self._token: str | None = None
        self._expires_at: float = 0.0
        self._lock = asyncio.Lock()

    @classmethod
    def from_env(cls) -> RollerClient:
        required = ("ROLLER_BASE_URL", "ROLLER_CLIENT_ID", "ROLLER_CLIENT_SECRET")
        values = {name: os.getenv(name) for name in required}
        missing = [name for name, value in values.items() if not value]

        if missing:
            raise RuntimeError(f"Missing environment variables: {', '.join(missing)}")

        return cls(
            base_url=values["ROLLER_BASE_URL"],
            client_id=values["ROLLER_CLIENT_ID"],
            client_secret=values["ROLLER_CLIENT_SECRET"],
        )

    def _token_is_valid(self) -> bool:
        return (
            self._token is not None and time.monotonic() < self._expires_at - REFRESH_MARGIN_SECONDS
        )

    def seconds_until_expiry(self) -> int:
        return max(0, int(self._expires_at - time.monotonic()))

    async def get_token(self, force_refresh: bool = False) -> str:
        if not force_refresh and self._token_is_valid():
            return self._token

        async with self._lock:
            if not force_refresh and self._token_is_valid():
                return self._token

            resp = await self._http.post(
                "/token",
                json={"client_id": self._client_id, "client_secret": self._client_secret},
            )

            if resp.status_code != 200:
                raise RollerAuthError(f"ROLLER /token returned {resp.status_code}: {resp.text}")

            data = resp.json()
            self._token = data["access_token"]
            self._expires_at = time.monotonic() + data.get("expires_in", 86400)

            return self._token

    async def request(self, method: str, path: str, **kwargs) -> httpx.Response:
        headers = dict(kwargs.pop("headers", {}) or {})
        headers["Authorization"] = f"Bearer {await self.get_token()}"
        resp = await self._http.request(method, path, headers=headers, **kwargs)

        if resp.status_code == 401:
            headers["Authorization"] = f"Bearer {await self.get_token(force_refresh=True)}"
            resp = await self._http.request(method, path, headers=headers, **kwargs)

        resp.raise_for_status()
        return resp

    async def aclose(self) -> None:
        await self._http.aclose()
