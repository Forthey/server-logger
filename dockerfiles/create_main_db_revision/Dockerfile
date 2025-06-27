FROM python:3.13-slim

LABEL authors="Forthey"

WORKDIR /main_service

COPY /main_service/requirements.txt .

RUN pip install --no-cache-dir --upgrade -r /main_service/requirements.txt

COPY /main_service/alembic.ini .

COPY /main_service/source/database/migrations source/database/migrations

COPY /main_service/ .

CMD ["alembic", "-c", "alembic.ini", "revision", "--autogenerate"]
