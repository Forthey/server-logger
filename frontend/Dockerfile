FROM node:22.14.0

RUN apt-get update && apt-get install -y gettext

WORKDIR /frontend

COPY public/config.template.json public/config.template.json

ARG AUTH_URL

RUN echo "Auth url is: $AUTH_URL"

RUN envsubst < public/config.template.json > public/config.json

COPY package.json ./

RUN npm install --only=prod

COPY . .

RUN npm run build

EXPOSE 3000

RUN npm install -g serve

CMD ["serve", "-s", "build"]
