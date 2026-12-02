from aiogram.types import Message


async def on_server_error(status_msg: Message, ex: Exception):
    print(f"Server Error: {ex}")
    await status_msg.edit_text(
        "⚠️ Ошибка сервера"
    )
