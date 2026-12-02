from uuid import uuid7

import httpx
from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from core.config.env import BACKEND_API_URL
from shared.backend.modules.msg.api_model.to_send import BackApiMsgTextToSend
from shared.backend.modules.session_service_tg_bot.jwt_access.create import create_tg_bot_access_token
from shared.utils.api_errors.on_network_error import on_network_error
from shared.utils.api_errors.on_server_error import on_server_error
from shared.utils.api_errors.on_unauthorized_user_error_case import on_unauthorized_user_error_case
from shared.utils.datetimes.now import now
from shared.utils.telegrams.get_telegram_user import get_telegram_user


router_any_message = Router()


# Handler for any text messages (echo function)
# Use the F.text magic filter to respond only to text
@router_any_message.message(F.text)
async def on_any_message(
        telegram_msg: Message,
        back_http_client: httpx.AsyncClient,
        state: FSMContext,
):
    status_msg = await telegram_msg.answer(
        "⏳⏳⏳ Отправляю сообщение..."
    )

    tg_bot_access_token_str, tg_bot_access_token = create_tg_bot_access_token(
        id=uuid7(),
        created_at=now(),
        tg_user_id=get_telegram_user(telegram_msg).id,
        tg_user_username=get_telegram_user(telegram_msg).username,
    )

    msg_text: str = telegram_msg.text

    try:
        response = await back_http_client.post(
            f"{BACKEND_API_URL}/msg",
            headers={
                "Authorization": f"Bearer {tg_bot_access_token_str}",
            },
            json=BackApiMsgTextToSend(
                text_content=msg_text,
            ).model_dump(),
        )

        if response.is_success:
            await status_msg.edit_text(
                "✅ Сообщение успешно отправлено"
            )
            return


        if await on_unauthorized_user_error_case(status_msg, response):
            return


    except httpx.RequestError as ex:
        await on_network_error(status_msg, ex)
    except Exception as ex:
        await on_server_error(status_msg, ex)
