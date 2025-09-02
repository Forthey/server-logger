FROM python:3.13-slim

LABEL authors="Forthey"

WORKDIR /sso

COPY /sso/requirements.txt requirements.txt

RUN pip install --no-cache-dir --upgrade -r /sso/requirements.txt

COPY /sso/ .

CMD ["python", "-u", "source/main.py"]