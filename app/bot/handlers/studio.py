from aiogram import F, Router
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile, CallbackQuery, Message

from app.bot.keyboards.studio import idea_keyboard, prompt_keyboard, provider_keyboard, result_keyboard
from app.core.config import get_settings
from app.db.session import SessionLocal
from app.providers.image.openrouter import decode_data_url
from app.providers.registry import build_provider_registry
from app.repositories.projects import ProjectRepository
from app.services.studio import StudioService

router = Router()
settings = get_settings()
providers = build_provider_registry(settings)


class StudioStates(StatesGroup):
    editing_prompt = State()


WELCOME = (
    "ARCHITECTURAL CONCEPT PROCESS\n\n"
    "Describe your idea.\n\n"
    "You can send one word, a sentence, a detailed brief, keywords, or references. "
    "The studio will turn it into a prompt, rendering direction, analysis, diagrams, and presentation material."
)


@router.message(Command("start"))
async def start(message: Message):
    await _ensure_user_and_notify_owner(message)
    await message.answer(WELCOME)


@router.message(Command("projects"))
async def projects(message: Message):
    await _ensure_user_and_notify_owner(message)
    async with SessionLocal() as session:
        repo = ProjectRepository(session)
        items = await repo.list_projects(message.from_user.id)
    if not items:
        await message.answer("No projects yet. Send an architectural idea to begin.")
        return
    text = "\n".join(f"{project.id}. {project.title} - {project.status}" for project in items[:20])
    await message.answer(f"Projects:\n\n{text}\n\nUse /open <id>, /continue <id>, or /delete <id>.")


@router.message(Command("open"))
@router.message(Command("continue"))
async def open_project(message: Message, command: CommandObject):
    if not command.args or not command.args.strip().isdigit():
        await message.answer("Use /open <project_id>.")
        return
    async with SessionLocal() as session:
        repo = ProjectRepository(session)
        project = await repo.get_project_for_user(int(command.args), message.from_user.id)
    if not project:
        await message.answer("Project not found.")
        return
    await message.answer(
        f"{project.title}\n\nIdea:\n{project.original_idea}\n\nPrompt:\n{project.final_prompt or 'Not generated yet.'}",
        reply_markup=prompt_keyboard(project.id) if project.final_prompt else idea_keyboard(project.id),
    )


@router.message(Command("delete"))
async def delete_project(message: Message, command: CommandObject):
    if not command.args or not command.args.strip().isdigit():
        await message.answer("Use /delete <project_id>.")
        return
    async with SessionLocal() as session:
        repo = ProjectRepository(session)
        deleted = await repo.delete_project_for_user(int(command.args), message.from_user.id)
        await session.commit()
    await message.answer("Project deleted." if deleted else "Project not found.")


@router.message(Command("admin"))
async def admin(message: Message):
    await _ensure_user_and_notify_owner(message)
    if not await _is_owner(message):
        await message.answer("This area is available to the studio owner only.")
        return
    await message.answer(
        "Admin Panel\n\n"
        f"Enabled providers: {', '.join(providers.names())}\n"
        "Use the FastAPI admin endpoints for analytics, provider toggles, cost tracking, and broadcasts."
    )


@router.message(Command("myid"))
async def myid(message: Message):
    await _ensure_user_and_notify_owner(message)
    await message.answer(f"Your Telegram ID is:\n{message.from_user.id}")


@router.message(F.text)
async def receive_idea(message: Message):
    idea = message.text.strip()
    if len(idea) < 2:
        await message.answer("Send a little more about the architectural idea.")
        return
    await _ensure_user_and_notify_owner(message)
    async with SessionLocal() as session:
        studio = StudioService(session, providers)
        project = await studio.create_project_from_telegram(message.from_user, idea)
        await session.commit()
    await message.answer(
        f"ARCHITECTURAL CONCEPT PROCESS\n\nProject: {project.title}\n\nIdea received:\n{idea}",
        reply_markup=idea_keyboard(project.id),
    )


@router.callback_query(F.data == "projects")
async def projects_callback(callback: CallbackQuery):
    await callback.answer()
    await projects(callback.message)


@router.callback_query(F.data.startswith("prompt:"))
async def efficient_prompt(callback: CallbackQuery):
    project_id = int(callback.data.split(":")[1])
    async with SessionLocal() as session:
        repo = ProjectRepository(session)
        project = await repo.get_project_for_user(project_id, callback.from_user.id)
        if not project:
            await callback.answer("Project not found.", show_alert=True)
            return
        studio = StudioService(session, providers)
        result = await studio.improve_prompt(project)
        await session.commit()
    await callback.message.answer(
        f"Efficient Prompt\n\n{result.content}",
        reply_markup=prompt_keyboard(project_id),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("edit_prompt:"))
async def edit_prompt(callback: CallbackQuery, state: FSMContext):
    project_id = int(callback.data.split(":")[1])
    await state.set_state(StudioStates.editing_prompt)
    await state.update_data(project_id=project_id)
    await callback.message.answer("Send the edited final prompt.")
    await callback.answer()


@router.message(StudioStates.editing_prompt, F.text)
async def save_edited_prompt(message: Message, state: FSMContext):
    data = await state.get_data()
    project_id = data["project_id"]
    async with SessionLocal() as session:
        repo = ProjectRepository(session)
        project = await repo.get_project_for_user(project_id, message.from_user.id)
        if not project:
            await message.answer("Project not found.")
            await state.clear()
            return
        await repo.set_prompt(project, message.text.strip())
        await session.commit()
    await state.clear()
    await message.answer("Prompt updated.", reply_markup=prompt_keyboard(project_id))


@router.callback_query(F.data.startswith("run:"))
async def run_prompt(callback: CallbackQuery):
    project_id = int(callback.data.split(":")[1])
    await callback.message.answer("Select AI provider:", reply_markup=provider_keyboard(project_id, providers.names()))
    await callback.answer()


@router.callback_query(F.data.startswith("gen:"))
async def generate(callback: CallbackQuery):
    _, project_id_raw, provider_name = callback.data.split(":")
    project_id = int(project_id_raw)
    selected = providers.names() if provider_name == "all" else [provider_name]
    async with SessionLocal() as session:
        repo = ProjectRepository(session)
        project = await repo.get_project_for_user(project_id, callback.from_user.id)
        if not project:
            await callback.answer("Project not found.", show_alert=True)
            return
        studio = StudioService(session, providers)
        results = await studio.generate_images(project, selected)
        await session.commit()
    for result in results:
        caption = f"{result.title}\nProvider: {result.provider}\n\n{result.content or ''}"
        await _send_result_photo_or_text(callback.message, result.asset_url, caption)
    await callback.message.answer("Next studio actions:", reply_markup=result_keyboard(project_id))
    await callback.answer()


@router.callback_query(F.data.startswith("fallback:"))
async def generate_with_fallback(callback: CallbackQuery):
    project_id = int(callback.data.split(":")[1])
    async with SessionLocal() as session:
        repo = ProjectRepository(session)
        project = await repo.get_project_for_user(project_id, callback.from_user.id)
        if not project:
            await callback.answer("Project not found.", show_alert=True)
            return
        studio = StudioService(session, providers)
        try:
            result = await studio.generate_image_with_fallback(project, providers.names())
        except RuntimeError:
            await session.commit()
            await callback.message.answer("All configured image providers failed. Check provider keys, credits, and model availability.")
            await callback.answer()
            return
        await session.commit()
    caption = f"{result.title}\nProvider: {result.provider}\n\n{result.content or ''}"
    await _send_result_photo_or_text(callback.message, result.asset_url, caption)
    await callback.message.answer("Next studio actions:", reply_markup=result_keyboard(project_id))
    await callback.answer()


@router.callback_query(F.data.startswith("analyze:"))
async def analyze(callback: CallbackQuery):
    await _project_text_action(callback, "analysis")


@router.callback_query(F.data.startswith("critic:"))
async def critic(callback: CallbackQuery):
    await _project_text_action(callback, "critic")


@router.callback_query(F.data.startswith("presentation:"))
async def presentation(callback: CallbackQuery):
    await _project_text_action(callback, "presentation")


@router.callback_query(F.data.startswith("process:"))
async def process(callback: CallbackQuery):
    await _project_text_action(callback, "process")


@router.callback_query(F.data.startswith("diagrams:"))
async def diagrams(callback: CallbackQuery):
    project_id = int(callback.data.split(":")[1])
    async with SessionLocal() as session:
        repo = ProjectRepository(session)
        project = await repo.get_project_for_user(project_id, callback.from_user.id)
        if not project:
            await callback.answer("Project not found.", show_alert=True)
            return
        studio = StudioService(session, providers)
        results = await studio.diagrams(project)
        await session.commit()
    await callback.message.answer("Architectural diagrams generated:")
    for result in results:
        caption = f"{result.title}\n{result.content or ''}"
        await _send_result_photo_or_text(callback.message, result.asset_url, caption)
    await callback.answer()


async def _project_text_action(callback: CallbackQuery, action: str):
    project_id = int(callback.data.split(":")[1])
    async with SessionLocal() as session:
        repo = ProjectRepository(session)
        project = await repo.get_project_for_user(project_id, callback.from_user.id)
        if not project:
            await callback.answer("Project not found.", show_alert=True)
            return
        studio = StudioService(session, providers)
        if action == "analysis":
            result = await studio.analyze(project)
            text = result.content or ""
        elif action == "critic":
            text = await studio.critic(project)
        elif action == "presentation":
            text = await studio.presentation(project)
        else:
            text = await studio.design_process(project)
        await session.commit()
    await callback.message.answer(text[:4096], reply_markup=result_keyboard(project_id))
    await callback.answer()


async def _send_result_photo_or_text(message: Message, asset_url: str | None, caption: str):
    if asset_url and asset_url.startswith("data:image/"):
        await message.answer_photo(
            BufferedInputFile(decode_data_url(asset_url), filename="architecture.png"),
            caption=caption[:1024],
        )
    elif asset_url:
        await message.answer_photo(asset_url, caption=caption[:1024])
    else:
        await message.answer(caption[:4096])


async def _ensure_user_and_notify_owner(message: Message):
    if not message.from_user:
        return
    async with SessionLocal() as session:
        repo = ProjectRepository(session)
        existing = await repo.get_user_by_telegram_id(message.from_user.id)
        user = await repo.get_or_create_user(
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            full_name=message.from_user.full_name,
        )
        claimed_owner = False
        if settings.auto_claim_first_owner and not settings.owner_ids:
            claimed_owner = await repo.claim_owner_if_first(user)
        owner_ids = await repo.list_owner_telegram_ids(settings.owner_ids)
        await session.commit()

    if claimed_owner:
        await message.answer(
            "Owner setup complete.\n\n"
            "You are now the bot owner/admin. You will receive new-user notifications here."
        )

    if existing or not owner_ids:
        return

    username = f"@{message.from_user.username}" if message.from_user.username else "No username"
    text = (
        "New user joined the bot\n\n"
        f"Name: {message.from_user.full_name}\n"
        f"Username: {username}\n"
        f"Telegram ID: {message.from_user.id}\n"
        f"Language: {message.from_user.language_code or 'unknown'}"
    )
    for owner_id in owner_ids:
        if owner_id == message.from_user.id:
            continue
        try:
            await message.bot.send_message(owner_id, text)
        except Exception:
            continue


async def _is_owner(message: Message) -> bool:
    if not message.from_user:
        return False
    async with SessionLocal() as session:
        repo = ProjectRepository(session)
        return await repo.is_owner(message.from_user.id, settings.owner_ids)
