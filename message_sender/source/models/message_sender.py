import asyncio
from datetime import timedelta
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from aiosmtplib import SMTP
from black import datetime

from logger import logger
from schemas import MessageDTO
from schemas.message import MessagePoolByEmail


class MessageSender:
    def __init__(self, api_email: str | None, api_password: str | None, smtp_url: str | None,
                 event_message_number: int, send_timeout: int):
        self.api_email: str | None = api_email
        self.api_password: str | None = api_password

        if smtp_url is None:
            return
        tmp = smtp_url.split(':')
        self.smtp_host = tmp[0]
        try:
            self.smtp_port = int(tmp[1])
        except ValueError:
            self.smtp_port = 465

        self.event_message_number: int = event_message_number
        self.send_timeout_minutes: int = send_timeout

        self.message_pool: dict[str, MessagePoolByEmail] = {}

    def __save_messages_as_md(self, email: str, messages: list[MessageDTO]):
        formatted_time = datetime.now().strftime("%Y_%m_%d %H_%M_%S")

        with open(f"fake_sent_messages/{email}_{formatted_time}.md", "w") as f:
            for message in messages:
                f.write(
                    f"# {message.title}\n"
                    f"{message.body}"
                )

    async def __send_messages_via_api(self, email: str, messages: list[MessageDTO]):
        msg = MIMEMultipart()
        msg["From"] = self.api_email
        msg["To"] = email
        msg["Subject"] = "Logger event"

        body: str = ""

        for message in messages:
            body += f"""
                    <h2>{message.title}</h2>
                    <p>{message.body}</p>
                    """

        msg.attach(MIMEText(body, "html"))

        smtp_client = SMTP(
            hostname=self.smtp_host,
            port=self.smtp_port,
            use_tls=True,
            username=self.api_email,
            password=self.api_password
        )

        logger.info(f"Sending message to client {email}...\n")
        try:
            async with smtp_client:
                await smtp_client.send_message(msg)
        except Exception as e:
            logger.warning(f"Error sending message: {e}")

    async def __send_messages(self, email: str, messages: list[MessageDTO]):
        if self.api_email is None or self.api_password is None:
            logger.warning(f"API is not defined, saving messages as *.md file...")
            self.__save_messages_as_md(email, messages)
        else:
            await self.__send_messages_via_api(email, messages)

    async def store_message_to_send(self, message: MessageDTO):
        if message.email not in self.message_pool:
            self.message_pool[message.email] = MessagePoolByEmail(
                pool=[message],
                timeout=datetime.now() + timedelta(minutes=self.send_timeout_minutes)
            )
            return

        self.message_pool[message.email].pool.append(message)
        if (datetime.now() > self.message_pool[message.email].timeout or
                self.event_message_number <= len(self.message_pool[message.email].pool)):
            await self.__send_messages(message.email, self.message_pool.pop(message.email).pool)
