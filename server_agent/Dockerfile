FROM python:3.13-alpine

LABEL authors="Forthey"

WORKDIR /agent

COPY requirements.txt requirements.txt

RUN pip install --no-cache-dir --upgrade -r requirements.txt

COPY . .

CMD ["python", "-u", "source/main.py"]
