from app.providers.base import ArchitectureAIProvider
from app.schemas.ai import ProviderRequest, ProviderResult


class MockArchitectureProvider(ArchitectureAIProvider):
    name = "mock"
    display_name = "Studio Mock"

    async def improve_prompt(self, request: ProviderRequest) -> ProviderResult:
        idea = request.idea.strip()
        prompt = (
            f"Contemporary architectural concept inspired by {idea}, "
            "clear spatial hierarchy, refined massing, climate-aware design, "
            "expressive material palette, realistic textures, natural daylight, "
            "competition-board quality, cinematic architectural visualization, "
            "high-detail facade, professional archviz composition."
        )
        return ProviderResult(provider=self.name, output_type="prompt", title="Efficient Prompt", content=prompt)

    async def generate_image(self, request: ProviderRequest) -> ProviderResult:
        prompt = request.prompt or request.idea
        return ProviderResult(
            provider=self.name,
            output_type="image",
            title="Mock Architectural Rendering",
            content=f"Image generation placeholder for: {prompt}",
            asset_url="https://placehold.co/1400x900/png?text=Architectural+Concept+Rendering",
        )

    async def generate_diagrams(self, request: ProviderRequest) -> list[ProviderResult]:
        diagram_types = request.diagram_types or [
            "Concept Diagram",
            "Form Evolution Diagram",
            "Massing Diagram",
            "Zoning Diagram",
            "Circulation Diagram",
            "Environmental Diagram",
            "Exploded Axonometric",
            "Design Process Diagram",
        ]
        return [
            ProviderResult(
                provider=self.name,
                output_type="diagram",
                title=diagram_type,
                content=(
                    f"Minimal black-and-white architectural {diagram_type.lower()} "
                    f"for concept: {request.prompt or request.idea}."
                ),
                asset_url=f"https://placehold.co/1200x800/png?text={diagram_type.replace(' ', '+')}",
            )
            for diagram_type in diagram_types
        ]

    async def analyze_concept(self, request: ProviderRequest) -> ProviderResult:
        prompt = request.prompt or request.idea
        content = (
            "Inspiration: The proposal translates the user's reference into an architectural ordering principle.\n"
            "Design philosophy: Form, material, and atmosphere are treated as one concept system.\n"
            "Form language: Volumes should be composed with a readable hierarchy and a strong silhouette.\n"
            "Materiality: Use tactile primary materials supported by precise secondary detailing.\n"
            "Spatial organization: Public, semi-public, and service spaces should be legible in plan and section.\n"
            "Environmental strategy: Orient openings, mass, shade, and landscape to strengthen comfort and narrative.\n\n"
            f"Base prompt: {prompt}"
        )
        return ProviderResult(provider=self.name, output_type="analysis", title="Architectural Concept Analysis", content=content)

