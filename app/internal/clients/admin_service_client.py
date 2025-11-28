import httpx

from app.core.config import settings


class AdminServiceClient:
    def __init__(self):
        self.base_url = settings.admin_service.BASE_URL
        self.token = settings.admin_service.SECRET_KEY
        self.client = httpx.AsyncClient(base_url=self.base_url)

    async def _get_headers(self) -> dict:
        headers = {"Content-Type": "application/json", "x-platform": "app"}

        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    async def get(self, path: str, params: dict = None):
        headers = await self._get_headers()
        response = await self.client.get(path, headers=headers, params=params)
        response.raise_for_status()
        return response.json()

    async def post(self, path: str, data: dict = None):
        headers = await self._get_headers()
        response = await self.client.post(path, headers=headers, json=data)
        response.raise_for_status()
        return response.json()

    async def close(self):
        await self.client.aclose()
