import asyncio

from sqlalchemy.ext.asyncio import AsyncSession

from app.providers.registry import ProviderRegistry
from app.repositories.projects import ProjectRepository
from app.schemas.ai import ProviderRequest, ProviderResult
from app.services.agents import ConceptAgent, CriticAgent, DesignProcessAgent, PresentationAgent


DIAGRAM_TYPES = [
    "Concept Diagram",
    "Inspiration Diagram",
    "Form Evolution Diagram",
    "Massing Diagram",
    "Zoning Diagram",
    "Circulation Diagram",
    "Program Diagram",
    "Structural Diagram",
    "Environmental Diagram",
    "Sun Analysis",
    "Wind Analysis",
    "Material Diagram",
    "Landscape Diagram",
    "Exploded Axonometric",
    "Design Process Diagram",
]


class StudioService:
    def __init__(self, session: AsyncSession, providers: ProviderRegistry):
        self.repo = ProjectRepository(session)
        self.providers = providers
        self.concept_agent = ConceptAgent()
        self.critic_agent = CriticAgent()
        self.presentation_agent = PresentationAgent()
        self.process_agent = DesignProcessAgent()

    async def create_project_from_telegram(self, telegram_user, idea: str):
        user = await self.repo.get_or_create_user(
            telegram_id=telegram_user.id,
            username=telegram_user.username,
            full_name=telegram_user.full_name,
        )
        framed = await self.concept_agent.frame_project(idea)
        return await self.repo.create_project(user=user, idea=idea, title=framed["title"])

    async def improve_prompt(self, project, provider_name: str = "mock") -> ProviderResult:
        provider = self.providers.get(provider_name)
        result = await provider.improve_prompt(ProviderRequest(project_id=project.id, idea=project.original_idea))
        await self.repo.set_prompt(project, result.content or project.original_idea)
        await self.repo.save_output(project, result)
        return result

    async def generate_images(self, project, provider_names: list[str]) -> list[ProviderResult]:
        request = ProviderRequest(project_id=project.id, idea=project.original_idea, prompt=project.final_prompt)
        tasks = [self.providers.get(name).generate_image(request) for name in provider_names]
        raw_results = await asyncio.gather(*tasks, return_exceptions=True)
        results = [result for result in raw_results if isinstance(result, ProviderResult)]
        errors = [str(result) for result in raw_results if isinstance(result, Exception)]
        for result in results:
            await self.repo.save_output(project, result)
        if errors:
            project.metadata_json = {**project.metadata_json, "last_generation_errors": errors}
        project.status = "rendered"
        return results

    async def generate_image_with_fallback(self, project, provider_names: list[str]) -> ProviderResult:
        request = ProviderRequest(project_id=project.id, idea=project.original_idea, prompt=project.final_prompt)
        errors: list[dict[str, str]] = []
        for provider_name in provider_names:
            try:
                result = await self.providers.get(provider_name).generate_image(request)
            except Exception as exc:
                errors.append({"provider": provider_name, "error": str(exc)})
                continue
            await self.repo.save_output(project, result)
            project.status = "rendered"
            project.metadata_json = {**project.metadata_json, "last_fallback_errors": errors}
            return result
        project.metadata_json = {**project.metadata_json, "last_fallback_errors": errors}
        raise RuntimeError("All configured image providers failed.")

    async def analyze(self, project, provider_name: str = "mock") -> ProviderResult:
        request = ProviderRequest(project_id=project.id, idea=project.original_idea, prompt=project.final_prompt)
        result = await self.providers.get(provider_name).analyze_concept(request)
        await self.repo.save_output(project, result)
        return result

    async def diagrams(self, project, provider_name: str = "mock") -> list[ProviderResult]:
        request = ProviderRequest(
            project_id=project.id,
            idea=project.original_idea,
            prompt=project.final_prompt,
            diagram_types=DIAGRAM_TYPES,
        )
        results = await self.providers.get(provider_name).generate_diagrams(request)
        for result in results:
            await self.repo.save_output(project, result)
        return results

    async def critic(self, project) -> str:
        return await self.critic_agent.review(
            ProviderRequest(project_id=project.id, idea=project.original_idea, prompt=project.final_prompt)
        )

    async def presentation(self, project) -> str:
        return await self.presentation_agent.create_texts(
            ProviderRequest(project_id=project.id, idea=project.original_idea, prompt=project.final_prompt)
        )

    async def design_process(self, project) -> str:
        return await self.process_agent.generate(
            ProviderRequest(project_id=project.id, idea=project.original_idea, prompt=project.final_prompt)
        )
