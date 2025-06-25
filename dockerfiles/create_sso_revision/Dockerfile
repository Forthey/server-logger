FROM python:3.13-slim

LABEL authors="Forthey"

WORKDIR /sso

COPY /sso/requirements.txt .

RUN pip install --no-cache-dir --upgrade -r /sso/requirements.txt

COPY /sso/alembic.ini .

COPY /sso/source/database/migrations source/database/migrations

COPY /sso/ .

CMD ["alembic", "-c", "alembic.ini", "revision", "--autogenerate"]
