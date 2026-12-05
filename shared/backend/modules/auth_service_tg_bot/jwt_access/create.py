from datetime import datetime
from uuid import UUID

import jwt

from core.config.env import TG_BOT_ACCESS_TOKEN_LIFETIME, TG_BOT_ACCESS_TOKEN_SECRET
from shared.backend.core.jwt.jwt_bundle import JwtBundle
from shared.backend.modules.auth_service_tg_bot.jwt_access.token import TgBotAccessJwtPayload, TgBotAccessJwtBundle


def create_tg_bot_access_jwt_bundle(
        id: UUID,
        created_at: datetime,
        tg_user_id: int,
        tg_user_username: str,
) -> TgBotAccessJwtBundle:
    lifetime = TG_BOT_ACCESS_TOKEN_LIFETIME
    expires_at = created_at + lifetime

    payload = TgBotAccessJwtPayload(
        type="TgBotAccessToken",
        id=id,
        created_at=created_at,
        expires_at=expires_at,
        tg_user_id=tg_user_id,
        tg_user_username=tg_user_username,
    )

    raw = jwt.encode(
        payload=payload.model_dump(),
        key=TG_BOT_ACCESS_TOKEN_SECRET,
        algorithm="HS256"
    )

    raw = f"tg_bot_{raw}"

    return JwtBundle(raw, payload)
