from pydantic import BaseModel


class BackApiMsgTextToSend(BaseModel):
    text_content: str
