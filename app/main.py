import asyncio
import sys

from fastapi import FastAPI

from app.api.routes import router
from app.bot.factory import create_bot, create_dispatcher
from app.core.config import get_settings


settings = get_settings()
api_app = FastAPI(title=settings.app_name)
api_app.include_router(router)


async def run_bot():
    bot = create_bot()
    dispatcher = create_dispatcher()
    await dispatcher.start_polling(bot)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "api"
    if mode == "bot":
        asyncio.run(run_bot())
    else:
        import uvicorn

        uvicorn.run("app.main:api_app", host="0.0.0.0", port=8000, reload=settings.environment == "development")


if __name__ == "__main__":
    main()

