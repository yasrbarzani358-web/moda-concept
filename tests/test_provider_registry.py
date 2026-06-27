import pytest

from app.core.config import Settings
from app.providers.registry import build_provider_registry
from app.schemas.ai import ProviderRequest


@pytest.mark.asyncio
async def test_mock_provider_generates_full_studio_outputs():
    registry = build_provider_registry(Settings(enable_mock_provider=True, enabled_providers="mock"))
    provider = registry.get("mock")
    request = ProviderRequest(idea="Mountain inspired museum")

    prompt = await provider.improve_prompt(request)
    analysis = await provider.analyze_concept(request)
    diagrams = await provider.generate_diagrams(request)

    assert "Contemporary architectural concept" in prompt.content
    assert "Inspiration:" in analysis.content
    assert diagrams

