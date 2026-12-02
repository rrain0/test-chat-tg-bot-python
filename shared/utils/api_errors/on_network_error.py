from aiogram.types import Message
import httpx


async def on_network_error(status_msg: Message, ex: httpx.RequestError):
    print(f"Network error for {ex.request.url}: {ex}")
    await status_msg.edit_text(
        "⚠️ Ошибка сети"
    )
