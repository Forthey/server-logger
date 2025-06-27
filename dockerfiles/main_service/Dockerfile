FROM python:3.13-slim

LABEL authors="Forthey"

WORKDIR /main_service

COPY /main_service/requirements.txt requirements.txt

RUN pip install --no-cache-dir --upgrade -r /main_service/requirements.txt

COPY /main_service/ .

CMD ["python", "-u", "source/main.py"]