from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.project import AIOutput, Project, User
from app.schemas.ai import ProviderResult


class ProjectRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_user_by_telegram_id(self, telegram_id: int) -> User | None:
        result = await self.session.execute(select(User).where(User.telegram_id == telegram_id))
        return result.scalar_one_or_none()

    async def get_or_create_user(self, telegram_id: int, username: str | None, full_name: str | None) -> User:
        user = await self.get_user_by_telegram_id(telegram_id)
        if user:
            user.username = username
            user.full_name = full_name
            return user
        user = User(telegram_id=telegram_id, username=username, full_name=full_name)
        self.session.add(user)
        await self.session.flush()
        return user

    async def owner_count(self) -> int:
        result = await self.session.scalar(select(func.count(User.id)).where(User.is_owner.is_(True)))
        return result or 0

    async def claim_owner_if_first(self, user: User) -> bool:
        if user.is_owner:
            return False
        if await self.owner_count() > 0:
            return False
        user.is_owner = True
        await self.session.flush()
        return True

    async def is_owner(self, telegram_id: int, env_owner_ids: set[int]) -> bool:
        if telegram_id in env_owner_ids:
            return True
        user = await self.get_user_by_telegram_id(telegram_id)
        return bool(user and user.is_owner)

    async def list_owner_telegram_ids(self, env_owner_ids: set[int]) -> list[int]:
        result = await self.session.execute(select(User.telegram_id).where(User.is_owner.is_(True)))
        ids = set(result.scalars())
        ids.update(env_owner_ids)
        return list(ids)

    async def create_project(self, user: User, idea: str, title: str | None = None) -> Project:
        project = Project(user_id=user.id, original_idea=idea, title=title or self._title_from_idea(idea))
        self.session.add(project)
        await self.session.flush()
        return project

    async def list_projects(self, telegram_id: int) -> list[Project]:
        result = await self.session.execute(
            select(Project).join(User).where(User.telegram_id == telegram_id).order_by(Project.updated_at.desc())
        )
        return list(result.scalars())

    async def get_project_for_user(self, project_id: int, telegram_id: int) -> Project | None:
        result = await self.session.execute(
            select(Project).join(User).where(Project.id == project_id, User.telegram_id == telegram_id)
        )
        return result.scalar_one_or_none()

    async def delete_project_for_user(self, project_id: int, telegram_id: int) -> bool:
        project = await self.get_project_for_user(project_id, telegram_id)
        if not project:
            return False
        await self.session.delete(project)
        return True

    async def save_output(self, project: Project, result: ProviderResult) -> AIOutput:
        output = AIOutput(
            project_id=project.id,
            provider=result.provider,
            output_type=result.output_type,
            title=result.title,
            content=result.content,
            asset_url=result.asset_url,
            payload=result.payload,
        )
        self.session.add(output)
        await self.session.flush()
        return output

    async def set_prompt(self, project: Project, prompt: str) -> Project:
        project.final_prompt = prompt
        project.status = "prompt_ready"
        await self.session.flush()
        return project

    @staticmethod
    def _title_from_idea(idea: str) -> str:
        cleaned = " ".join(idea.strip().split())
        return cleaned[:60] or "Untitled Concept"
