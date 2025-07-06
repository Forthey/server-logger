import asyncio
import time

from config import settings
from settings_receiver import SettingsReceiver
from logger import logger

if __name__ == "__main__":
    while True:
        settings_receiver = SettingsReceiver(settings.processor_url, settings.secret_key, settings.fake_ip)
        try:
            asyncio.run(settings_receiver.run())
        except KeyboardInterrupt:
            logger.warning("Agent was stopped")
            break
        except Exception as e:
            logger.error(e)
            raise e
            time.sleep(3)
