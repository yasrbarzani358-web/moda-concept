from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def idea_keyboard(project_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Efficient Prompt", callback_data=f"prompt:{project_id}")],
            [InlineKeyboardButton(text="Projects", callback_data="projects")],
        ]
    )


def prompt_keyboard(project_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Edit Prompt", callback_data=f"edit_prompt:{project_id}"),
                InlineKeyboardButton(text="Run Prompt", callback_data=f"run:{project_id}"),
            ],
            [InlineKeyboardButton(text="Design Process", callback_data=f"process:{project_id}")],
        ]
    )


def provider_keyboard(project_id: int, providers: list[str]) -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(text=name.title(), callback_data=f"gen:{project_id}:{name}")] for name in providers]
    if len(providers) > 1:
        rows.append([InlineKeyboardButton(text="Generate With All", callback_data=f"gen:{project_id}:all")])
        rows.append([InlineKeyboardButton(text="Auto Fallback", callback_data=f"fallback:{project_id}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def result_keyboard(project_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Run Again", callback_data=f"run:{project_id}"),
                InlineKeyboardButton(text="Improve Prompt", callback_data=f"prompt:{project_id}"),
            ],
            [
                InlineKeyboardButton(text="Analyze Concept", callback_data=f"analyze:{project_id}"),
                InlineKeyboardButton(text="Generate Diagrams", callback_data=f"diagrams:{project_id}"),
            ],
            [
                InlineKeyboardButton(text="Design Critic", callback_data=f"critic:{project_id}"),
                InlineKeyboardButton(text="Presentation Assistant", callback_data=f"presentation:{project_id}"),
            ],
        ]
    )
