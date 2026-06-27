from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.storage.redis import RedisStorage
from redis.asyncio import Redis

from app.bot.handlers.studio import router as studio_router
from app.core.config import get_settings


def create_dispatcher() -> Dispatcher:
    settings = get_settings()
    if settings.redis_url:
        redis = Redis.from_url(settings.redis_url)
        storage = RedisStorage(redis=redis)
    else:
        storage = MemoryStorage()
    dispatcher = Dispatcher(storage=storage)
    dispatcher.include_router(studio_router)
    return dispatcher


def create_bot() -> Bot:
    settings = get_settings()
    if not settings.bot_token:
        raise RuntimeError("BOT_TOKEN is required to run Telegram bot mode.")
    return Bot(token=settings.bot_token)
