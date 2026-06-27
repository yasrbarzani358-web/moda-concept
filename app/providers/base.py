from abc import ABC, abstractmethod

from app.schemas.ai import ProviderRequest, ProviderResult


class ArchitectureAIProvider(ABC):
    name: str
    display_name: str
    supports_images: bool = True
    supports_diagrams: bool = True

    @abstractmethod
    async def improve_prompt(self, request: ProviderRequest) -> ProviderResult:
        raise NotImplementedError

    @abstractmethod
    async def generate_image(self, request: ProviderRequest) -> ProviderResult:
        raise NotImplementedError

    @abstractmethod
    async def generate_diagrams(self, request: ProviderRequest) -> list[ProviderResult]:
        raise NotImplementedError

    @abstractmethod
    async def analyze_concept(self, request: ProviderRequest) -> ProviderResult:
        raise NotImplementedError

