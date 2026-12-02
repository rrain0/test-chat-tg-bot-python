from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram import Router


router_start = Router()


# /start
@router_start.message(CommandStart())
async def on_start_command(telegram_msg: Message) -> None:
    await telegram_msg.answer(
        "Бот работает"
    )
