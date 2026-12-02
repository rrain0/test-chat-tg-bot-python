import textwrap
from uuid import uuid7

import httpx
from aiogram import F
from aiogram.filters import Command
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from aiogram import Router

from shared.backend.modules.session_service_tg_bot.jwt_access.create import create_tg_bot_access_token
from shared.backend.modules.auth_user_tg_bot.api_model.logged_in import BackApiTgBotUserLoggedIn
from shared.backend.modules.auth_user.api_errors.username_exists import username_exists_error_case
from shared.backend.modules.auth_user.api_model.to_signup import BackApiUserToSignup
from shared.backend.modules.user.validators.user_to_signup_username import validate_user_to_signup_username
from shared.backend.modules.user.validators.user_to_signup_pwd import validate_user_to_signup_pwd
from core.config.env import BACKEND_API_URL
from shared.utils.api_errors.on_network_error import on_network_error
from shared.utils.api_errors.on_server_error import on_server_error
from shared.utils.api_errors.response_match_error_case import response_match_error_case
from shared.utils.datetimes.now import now
from shared.utils.telegrams.get_telegram_user import get_telegram_user



router_signup = Router()



class SignupStates(StatesGroup):
    waiting_for_login = State()  # Ожидаем ввод логина
    waiting_for_pwd = State()  # Ожидаем ввод пароля


# /signup
@router_signup.message(Command("signup"))
async def on_signup_command(telegram_msg: Message, state: FSMContext) -> None:
    await state.set_state(SignupStates.waiting_for_login)
    await telegram_msg.answer(textwrap.dedent("""
        🔑 Введите юзернейм (он же логин)
        
        Длина юзернейма должна быть в диапазоне от 4 до 32 символов.
    """))


@router_signup.message(SignupStates.waiting_for_login, F.text)
async def process_username(telegram_msg: Message, state: FSMContext):
    username: str = telegram_msg.text

    try:
        validate_user_to_signup_username(username)
    except Exception:
        await telegram_msg.answer(textwrap.dedent("""
            ❌ Некорректный формат
            
            Длина юзернейма должна быть в диапазоне от 4 до 32 символов.
            
            🔑 Введите юзернейм (он же логин)
        """))
        return

    await state.update_data(username=username)

    await state.set_state(SignupStates.waiting_for_pwd)
    await telegram_msg.answer(textwrap.dedent("""
        🔒 Введите пароль
        
        Длина пароля должна быть от 8 до 100 символов.
        Пароль должен содержать цифры и не цифры.
    """))


@router_signup.message(SignupStates.waiting_for_pwd, F.text)
async def process_pwd(
        telegram_msg: Message,
        state: FSMContext,
        back_http_client: httpx.AsyncClient,
):
    pwd: str = telegram_msg.text
    #await telegram_msg.edit_text(
    #    "●●●●●●●●●●●●"
    #)

    try:
        validate_user_to_signup_pwd(pwd)
    except:
        await telegram_msg.answer(textwrap.dedent("""
            ❌ Некорректный формат
            
            Длина пароля должна быть в диапазоне от 8 до 100 символов.
            Пароль должен содержать цифры и не цифры.
            
            🔒 Введите пароль
        """))
        return

    state_data = await state.get_data()
    username: str = state_data.pop("username")

    await state.set_state(None)

    status_msg = await telegram_msg.answer(
        "⏳⏳⏳ Регистрируюсь..."
    )

    tg_bot_access_token_str, tg_bot_access_token = create_tg_bot_access_token(
        id=uuid7(),
        created_at=now(),
        tg_user_id=get_telegram_user(telegram_msg).id,
        tg_user_username=get_telegram_user(telegram_msg).username,
    )

    try:
        response = await back_http_client.post(
            f"{BACKEND_API_URL}/auth/tg-bot/signup",
            headers={
                "Authorization": f"Bearer {tg_bot_access_token_str}"
            },
            json=BackApiUserToSignup(
                username=username,
                pwd=pwd,
            ).model_dump(),
            timeout=10.0,
        )

        if response.is_success:
            data = BackApiTgBotUserLoggedIn.model_validate(response.json())
            await status_msg.edit_text(textwrap.dedent(f"""
                ✅ Вы успешно зарегистрировались!
                
                user_id: {data.user.id}
                user_username: {data.user.username}
                tg_user_id: {get_telegram_user(telegram_msg).id}
                tg_username: {get_telegram_user(telegram_msg).username}
            """))
            return


        if response_match_error_case(response, username_exists_error_case):
            await status_msg.edit_text(textwrap.dedent("""
                ❌ Юзернейм уже занят другим пользователем
                
                Войти: /login
                Зарегистрироваться: /signup
            """))


    except httpx.RequestError as ex:
        await on_network_error(status_msg, ex)
    except Exception as ex:
        await on_server_error(status_msg, ex)
