from uuid import uuid7

import httpx
from aiogram import F
from aiogram.filters import Command
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from aiogram import Router

from shared.backend.modules.session_service_tg_bot.jwt_access.create import create_tg_bot_access_token
from shared.utils.api_errors.response_match_error_case import response_match_error_case
from shared.backend.modules.auth_user.api_errors.invalid_user_credentials import invalid_user_credentials_error_case
from shared.backend.modules.auth_user_tg_bot.api_model.to_login import BackApiTgBotUserToLogin
from shared.backend.modules.auth_user_tg_bot.api_model.logged_in import BackApiTgBotUserLoggedIn
from core.config.env import BACKEND_API_URL
from shared.utils.datetimes.now import now
from shared.utils.telegrams.get_telegram_user import get_telegram_user



router_login = Router()



class LoginStates(StatesGroup):
    waiting_for_login = State()  # Ожидаем ввод логина
    waiting_for_pwd = State()  # Ожидаем ввод пароля


# /login
@router_login.message(Command("login"))
async def on_login_command(telegram_msg: Message, state: FSMContext) -> None:
    # Transition the user to the login-awaiting state
    await state.set_state(LoginStates.waiting_for_login)
    await telegram_msg.answer("🔑 Введите логин:")


@router_login.message(LoginStates.waiting_for_login, F.text)
async def process_login(telegram_msg: Message, state: FSMContext):
    # Save the entered login into FSM (in-memory storage) temp storage
    await state.update_data(login=telegram_msg.text)

    # Transition to the next state - waiting for a password
    await state.set_state(LoginStates.waiting_for_pwd)
    await telegram_msg.answer("🔒 Введите пароль:")


@router_login.message(LoginStates.waiting_for_pwd, F.text)
async def process_pwd(
        telegram_msg: Message,
        state: FSMContext,
        back_http_client: httpx.AsyncClient,
):
    pwd: str = telegram_msg.text
    #await tg_msg.edit_text("●●●●●●●●●●●●")

    # Retrieve previously saved data (the login)
    user_data = await state.get_data()
    login: str = user_data.pop("login")

    # Clear the context immediately for the user be able to use bot again
    await state.set_state(None)

    # Send status message to show user the bot is processing data
    status_msg = await telegram_msg.answer("⏳⏳⏳ Вхожу в аккаунт...")

    tg_bot_access_token_str, tg_bot_access_token = create_tg_bot_access_token(
        id=uuid7(),
        created_at=now(),
        tg_user_id=get_telegram_user(telegram_msg).id,
        tg_user_username=get_telegram_user(telegram_msg).username,
    )

    try:
        response = await back_http_client.post(
            f"{BACKEND_API_URL}/auth/tg-bot/login",
            headers={
                "Authorization": f"Bearer {tg_bot_access_token_str}"
            },
            json=BackApiTgBotUserToLogin(
                login=login,
                pwd=pwd,
            ).model_dump(mode="json"),
            timeout=10.0,
        )

        if response.status_code == 200:
            data = BackApiTgBotUserLoggedIn.model_validate(response.json())

            await status_msg.edit_text(
                f"✅ Вы успешно авторизовались!\n"
                f"user_id: {data.user.id}\n"
                f"user_username: {data.user.username}\n"
                f"tg_user_id: {get_telegram_user(telegram_msg).id}\n"
                f"tg_user_username: {get_telegram_user(telegram_msg).username}\n"
            )

        elif response_match_error_case(response, invalid_user_credentials_error_case):
            await status_msg.edit_text(
                "❌ Неверный логин или пароль.\n"
                "Войти: /login\n"
                "Зарегистрироваться: /signup\n"
            )

        else:
            raise RuntimeError("Unknown error case")

    except Exception as ex:
        print(f"Server Error: {ex}")
        await status_msg.edit_text("⚠️ Ошибка сервера")


