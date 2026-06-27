import httpx

from app.providers.base import ArchitectureAIProvider
from app.schemas.ai import ProviderRequest, ProviderResult


class HTTPProviderConfigError(RuntimeError):
    pass


class HTTPArchitectureProvider(ArchitectureAIProvider):
    def __init__(self, api_key: str | None, endpoint: str | None = None):
        self.api_key = api_key
        self.endpoint = endpoint

    def _headers(self) -> dict[str, str]:
        if not self.api_key:
            raise HTTPProviderConfigError(f"{self.display_name} API key is not configured.")
        return {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}

    async def _post(self, path: str, payload: dict) -> dict:
        if not self.endpoint:
            raise HTTPProviderConfigError(f"{self.display_name} endpoint is not configured.")
        async with httpx.AsyncClient(timeout=120) as client:
            response = await client.post(f"{self.endpoint.rstrip('/')}/{path.lstrip('/')}", json=payload, headers=self._headers())
            response.raise_for_status()
            return response.json()

    async def improve_prompt(self, request: ProviderRequest) -> ProviderResult:
        raise NotImplementedError(f"{self.display_name} prompt adapter must map the provider API.")

    async def generate_image(self, request: ProviderRequest) -> ProviderResult:
        raise NotImplementedError(f"{self.display_name} image adapter must map the provider API.")

    async def generate_diagrams(self, request: ProviderRequest) -> list[ProviderResult]:
        raise NotImplementedError(f"{self.display_name} diagram adapter must map the provider API.")

    async def analyze_concept(self, request: ProviderRequest) -> ProviderResult:
        raise NotImplementedError(f"{self.display_name} analysis adapter must map the provider API.")

