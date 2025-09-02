FROM python:3.13-slim

LABEL authors="Forthey"

WORKDIR /agent_processor

COPY /agent_processor/requirements.txt requirements.txt

RUN pip install --no-cache-dir --upgrade -r /agent_processor/requirements.txt

COPY /agent_processor/ .

CMD ["python", "-u", "source/main.py"]
