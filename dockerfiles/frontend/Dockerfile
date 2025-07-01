FROM node:22.14.0

LABEL authors="azya0"

WORKDIR /frontend

COPY /frontend/package.json package.json

RUN npm install --only=prod

COPY /frontend/ .

RUN apt-get update && apt-get install -y gettext

COPY /frontend/public/config.template.json /frontend/public/config.template.json

ARG AUTH_URL
ARG MAIN_URL

RUN echo "Auth url is: $AUTH_URL"
RUN echo "Main url is: $MAIN_URL"

RUN envsubst < /frontend/public/config.template.json > /frontend/public/config.json

RUN npm run build

EXPOSE 3000

RUN npm install -g serve

CMD ["serve", "-s", "build"]
