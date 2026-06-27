from app.core.config import Settings
from app.providers.base import ArchitectureAIProvider
from app.providers.image.flux import FluxProvider
from app.providers.image.ideogram import IdeogramProvider
from app.providers.image.openai import OpenAIImageProvider
from app.providers.image.openrouter import OpenRouterProvider
from app.providers.image.recraft import RecraftProvider
from app.providers.mock import MockArchitectureProvider


class ProviderRegistry:
    def __init__(self, providers: list[ArchitectureAIProvider]):
        self._providers = {provider.name: provider for provider in providers}

    def get(self, name: str) -> ArchitectureAIProvider:
        if name not in self._providers:
            raise KeyError(f"AI provider is not registered: {name}")
        return self._providers[name]

    def all(self) -> list[ArchitectureAIProvider]:
        return list(self._providers.values())

    def names(self) -> list[str]:
        return list(self._providers)


def build_provider_registry(settings: Settings) -> ProviderRegistry:
    providers: list[ArchitectureAIProvider] = []
    if settings.enable_mock_provider or "mock" in settings.provider_names:
        providers.append(MockArchitectureProvider())

    if settings.openrouter_api_key and "openrouter" in settings.provider_names:
        providers.append(
            OpenRouterProvider(
                settings.openrouter_api_key,
                settings.openrouter_image_model,
                settings.openrouter_text_model,
                settings.openrouter_video_model,
            )
        )
    if settings.openai_api_key and "gpt_image" in settings.provider_names:
        providers.append(OpenAIImageProvider(settings.openai_api_key))
    if settings.flux_api_key and "flux" in settings.provider_names:
        providers.append(FluxProvider(settings.flux_api_key))
    if settings.ideogram_api_key and "ideogram" in settings.provider_names:
        providers.append(IdeogramProvider(settings.ideogram_api_key))
    if settings.recraft_api_key and "recraft" in settings.provider_names:
        providers.append(RecraftProvider(settings.recraft_api_key))

    return ProviderRegistry(providers)
