from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.db.session import get_session
from app.models.project import AIOutput, Project, ProviderConfig, User

router = APIRouter()


class ProviderToggle(BaseModel):
    enabled: bool


class BroadcastRequest(BaseModel):
    message: str


async def require_admin(
    settings: Settings = Depends(get_settings),
    x_admin_key: str | None = Header(default=None),
    x_owner_telegram_id: int | None = Header(default=None),
):
    key_ok = bool(settings.admin_api_key and x_admin_key == settings.admin_api_key)
    owner_ok = bool(x_owner_telegram_id and x_owner_telegram_id in settings.owner_ids)
    if not key_ok and not owner_ok:
        raise HTTPException(status_code=401, detail="Admin credentials are required.")


@router.get("/health")
async def health(settings: Settings = Depends(get_settings)):
    return {"status": "ok", "app": settings.app_name, "environment": settings.environment}


@router.get("/admin/analytics", dependencies=[Depends(require_admin)])
async def analytics(session: AsyncSession = Depends(get_session)):
    users = await session.scalar(select(func.count(User.id)))
    projects = await session.scalar(select(func.count(Project.id)))
    outputs = await session.scalar(select(func.count(AIOutput.id)))
    return {"users": users or 0, "projects": projects or 0, "outputs": outputs or 0}


@router.get("/admin/providers", dependencies=[Depends(require_admin)])
async def list_provider_configs(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(ProviderConfig).order_by(ProviderConfig.name))
    return [
        {
            "name": item.name,
            "enabled": item.enabled,
            "monthly_budget_cents": item.monthly_budget_cents,
            "spent_cents": item.spent_cents,
        }
        for item in result.scalars()
    ]


@router.patch("/admin/providers/{name}", dependencies=[Depends(require_admin)])
async def toggle_provider(name: str, body: ProviderToggle, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(ProviderConfig).where(ProviderConfig.name == name))
    provider = result.scalar_one_or_none()
    if not provider:
        provider = ProviderConfig(name=name, enabled=body.enabled)
        session.add(provider)
    else:
        provider.enabled = body.enabled
    await session.commit()
    return {"name": name, "enabled": body.enabled}


@router.post("/admin/broadcast", dependencies=[Depends(require_admin)])
async def broadcast(body: BroadcastRequest):
    if not body.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")
    return {"queued": True, "message": body.message}
