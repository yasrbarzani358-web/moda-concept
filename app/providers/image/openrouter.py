import base64

import httpx

from app.providers.base import ArchitectureAIProvider
from app.schemas.ai import ProviderRequest, ProviderResult


class OpenRouterProvider(ArchitectureAIProvider):
    name = "openrouter"
    display_name = "OpenRouter"

    def __init__(self, api_key: str, image_model: str, text_model: str, video_model: str):
        self.api_key = api_key
        self.image_model = image_model
        self.text_model = text_model
        self.video_model = video_model
        self.base_url = "https://openrouter.ai/api/v1"

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://architectural-concept-process.local",
            "X-Title": "Architectural Concept Process",
        }

    async def improve_prompt(self, request: ProviderRequest) -> ProviderResult:
        content = await self._chat(
            "You are Prompt AI inside a premium architectural studio. "
            "Create one advanced AI rendering prompt from the user idea. "
            "Include building type, concept, form language, materiality, atmosphere, lighting, camera, and render quality. "
            "Return only the final prompt.",
            request.idea,
        )
        return ProviderResult(provider=self.name, output_type="prompt", title="Efficient Prompt", content=content)

    async def analyze_concept(self, request: ProviderRequest) -> ProviderResult:
        content = await self._chat(
            "You are Concept AI and an architecture professor. Analyze the architectural concept using these headings: "
            "Inspiration, Design philosophy, Form language, Materiality, Spatial organization, Environmental strategies. "
            "Be specific and useful for a design jury.",
            request.prompt or request.idea,
        )
        return ProviderResult(provider=self.name, output_type="analysis", title="Architectural Concept Analysis", content=content)

    async def generate_image(self, request: ProviderRequest) -> ProviderResult:
        data = await self._post(
            "/images",
            {
                "model": self.image_model,
                "prompt": request.prompt or request.idea,
            },
        )
        image = (data.get("data") or [{}])[0]
        b64_json = image.get("b64_json")
        url = image.get("url")
        asset_url = url or (f"data:image/png;base64,{b64_json}" if b64_json else None)
        return ProviderResult(
            provider=self.name,
            output_type="image",
            title=f"Rendering - {self.image_model}",
            content="Architectural rendering generated through OpenRouter.",
            asset_url=asset_url,
            payload={"model": self.image_model, "response_id": data.get("id")},
        )

    async def generate_diagrams(self, request: ProviderRequest) -> list[ProviderResult]:
        results: list[ProviderResult] = []
        for diagram_type in request.diagram_types:
            prompt = (
                f"{diagram_type} for an architectural project. "
                f"Concept: {request.prompt or request.idea}. "
                "Minimal black and white architectural competition board diagram, clean linework, "
                "axonometric clarity, no photorealism, no people, no decorative color."
            )
            data = await self._post("/images", {"model": self.image_model, "prompt": prompt})
            image = (data.get("data") or [{}])[0]
            b64_json = image.get("b64_json")
            url = image.get("url")
            results.append(
                ProviderResult(
                    provider=self.name,
                    output_type="diagram",
                    title=diagram_type,
                    content=f"{diagram_type} generated as a minimal architectural diagram.",
                    asset_url=url or (f"data:image/png;base64,{b64_json}" if b64_json else None),
                    payload={"model": self.image_model, "response_id": data.get("id")},
                )
            )
        return results

    async def generate_video(self, prompt: str) -> dict:
        data = await self._post("/videos", {"model": self.video_model, "prompt": prompt})
        return {"provider": self.name, "model": self.video_model, **data}

    async def _chat(self, system: str, user: str) -> str:
        data = await self._post(
            "/chat/completions",
            {
                "model": self.text_model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            },
        )
        return data["choices"][0]["message"]["content"]

    async def _post(self, path: str, payload: dict) -> dict:
        async with httpx.AsyncClient(timeout=180) as client:
            response = await client.post(f"{self.base_url}{path}", headers=self._headers(), json=payload)
            response.raise_for_status()
            return response.json()


def decode_data_url(data_url: str) -> bytes:
    _, encoded = data_url.split(",", 1)
    return base64.b64decode(encoded)

