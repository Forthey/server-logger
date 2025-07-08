FROM python:3.13-slim

LABEL authors="Forthey"

WORKDIR /message_sender

COPY /message_sender/requirements.txt requirements.txt

RUN pip install --no-cache-dir --upgrade -r /message_sender/requirements.txt

COPY /message_sender/ .

CMD ["python", "-u", "source/main.py"]
