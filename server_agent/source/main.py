import asyncio

from config import settings
from filesystem.watcher import SettingsReceiver

if __name__ == "__main__":
    while True:
        settings_receiver = SettingsReceiver(settings.processor_url, settings.secret_key, settings.fake_ip)
        # try:
        settings_receiver.run()
        # except Exception as e:
        #     print(e)
