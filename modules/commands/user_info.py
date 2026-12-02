import textwrap

from aiogram.filters import Command
from aiogram.types import Message
from aiogram import Router


router_user_info = Router()


# /user_info
@router_user_info.message(Command("user_info"))
async def on_user_info_command(telegram_msg: Message):
    await telegram_msg.answer(textwrap.dedent(f"""
        User info
        
        tg_user_id: {telegram_msg.from_user.id}
        tg_username: {telegram_msg.from_user.username}
        tg_first_name: {telegram_msg.from_user.first_name}
        tg_last_name: {telegram_msg.from_user.last_name}
        tg_chat_id: {telegram_msg.chat.id}
    """))
