FROM node:22.14.0

RUN apt-get update && apt-get install -y gettext

COPY config.template.json .

RUN envsubst < config.template.json > config.json

WORKDIR /frontend

COPY package.json ./

RUN npm install --only=prod

COPY . .

RUN npm run build
