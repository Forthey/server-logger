# project_group_d

## Log simple is a project about convenient monitoring of your services' logs.

A solution for small and medium-sized companies. It works by implementing a docker container agent on your server.

The agent sends data to a centralized server, requests to which come from the client part (website)

## How to launch it?

1. clone this project using git  

```
git clone git@practicesaturn.gitlab.yandexcloud.net:group-d/project_group_d.git
```

2. Find the ```.env.example``` files. For each of them, create a ```.env``` file **in the same directory**. Copy the contents of the .env.example file to the ```.env``` file and add the missing lines.

#### **Example**

```.env.example``` (root directory):  

```
SSO_HOST=localhost
SSO_PORT=8080

SSO_POSTGRES_USER=
SSO_POSTGRES_PASSWORD=
SSO_POSTGRES_DB=sso
SSO_POSTGRES_PORT=5432
SSO_POSTGRES_HOST=sso-db

ADMINER_PORT=1984
SSO_HOST=localhost
SSO_PORT=8080
```

From it you need to create ```.env``` (in the same directory):

```
SSO_HOST=localhost
SSO_PORT=8080

SSO_POSTGRES_USER=test_postgres_user
SSO_POSTGRES_PASSWORD=test_postgres_user_password
SSO_POSTGRES_DB=sso
SSO_POSTGRES_PORT=5432
SSO_POSTGRES_HOST=sso-db

ADMINER_PORT=1984
SSO_HOST=localhost
SSO_PORT=8080
```

#### Please note that this must be done **FOR EVERY (!)** ```.env.example``` in the project

3. Run the project using docker

**Example:**

```
docker compose up
```

Don't forget to rebuild the project if changes have been made:

```
docker compose up --build
```
