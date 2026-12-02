from uuid import uuid7

import httpx
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from aiogram import Router

from shared.backend.modules.session_service_tg_bot.jwt_access.create import create_tg_bot_access_token
from shared.utils.api_errors.on_network_error import on_network_error
from shared.utils.api_errors.on_server_error import on_server_error
from core.config.env import BACKEND_API_URL
from shared.utils.api_errors.on_unauthorized_user_error_case import on_unauthorized_user_error_case
from shared.utils.datetimes.now import now
from shared.utils.telegrams.get_telegram_user import get_telegram_user



router_logout = Router()


# /logout
@router_logout.message(Command("logout"))
async def on_logout_command(
        telegram_msg: Message,
        state: FSMContext,
        back_http_client: httpx.AsyncClient,
):
    status_msg = await telegram_msg.answer(
        "⏳⏳⏳ Разлогиниваюсь..."
    )

    tg_bot_access_token_str, tg_bot_access_token = create_tg_bot_access_token(
        id=uuid7(),
        created_at=now(),
        tg_user_id=get_telegram_user(telegram_msg).id,
        tg_user_username=get_telegram_user(telegram_msg).username,
    )

    try:
        response = await back_http_client.post(
            f"{BACKEND_API_URL}/auth/tg-bot/logout",
            headers={
                "Authorization": f"Bearer {tg_bot_access_token_str}"
            },
            timeout=10.0,
        )


        if response.is_success:
            await status_msg.edit_text(
                "✅ Вы успешно разлогинились!"
            )
            return


        if await on_unauthorized_user_error_case(status_msg, response):
            return


    except httpx.RequestError as ex:
        await on_network_error(status_msg, ex)
    except Exception as ex:
        await on_server_error(status_msg, ex)
