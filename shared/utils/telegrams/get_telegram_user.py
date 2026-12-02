from aiogram.types import Message

from shared.utils.telegrams.telegram_user_wrapper import TelegramUserWrapper


def get_telegram_user(telegram_msg: Message) -> TelegramUserWrapper:
    return TelegramUserWrapper(telegram_msg.from_user)
