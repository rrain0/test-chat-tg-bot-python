import textwrap

from aiogram.types import Message
from httpx import Response

from shared.backend.modules.auth_user.api_errors.unauthorized_user import unauthorized_user_error_case
from shared.utils.api_errors.response_match_error_case import response_match_error_case


async def on_unauthorized_user_error_case(status_msg: Message, response: Response) -> bool:
    if response_match_error_case(response, unauthorized_user_error_case):
        await status_msg.edit_text(textwrap.dedent("""
            ⚠️  Вы не залогинены
            
            Войти: /login
            Зарегистрироваться: /signup
        """))
        return True
    return False
