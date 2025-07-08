import asyncio

from black import datetime

from logger import logger
from schemas import MessageDTO


class MessageSender:
    def __init__(self, api_key: str):
        self.api_key = api_key
        logger.info(f"Mail service API key: {self.api_key}")

    async def send_message(self, message: MessageDTO):
        logger.info(
            f"Sending message to client {message.email}...\n"
            f"\ttitle {message.title}"
        )

        formatted_time = datetime.now().strftime("%Y_%m_%d %H_%M_%S")

        with open(
                f"fake_sent_messages/{
                message.email}_{"_".join(message.title.replace("/", "").split(" "))}_{formatted_time}.md", "w"
        ) as f:
            f.write(
                f"# {message.title}\n"
                f"{message.body}"
            )

        await asyncio.sleep(1)
