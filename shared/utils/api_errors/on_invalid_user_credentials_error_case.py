import textwrap

from aiogram.types import Message
from httpx import Response

from shared.backend.modules.auth_user.api_errors.invalid_user_credentials import invalid_user_credentials_error_case
from shared.utils.api_errors.response_match_error_case import response_match_error_case


async def on_invalid_user_credentials_error_case(status_msg: Message, response: Response) -> bool:
    if response_match_error_case(response, invalid_user_credentials_error_case):
        await status_msg.edit_text(textwrap.dedent("""
            ❌ Неверный логин или пароль.
            
            Войти: /login
            Зарегистрироваться: /signup
        """))
        return True
    return False
