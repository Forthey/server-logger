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

# Common problems

### 1. Value is not set

![alt text](./documentation/variable_problem.png)

If you get one or more "The <...> variable is not set." errors when trying to run ```docker-compose.yaml```, it means that you forgot to specify the <...> variable in the ```.env``` file.

#### SOLUTION:

Specify the <...> variable in the ```.env``` file.

### 2. Database role problem

![alt text](./documentation/database_user_problem.png)

**PostgreSQL** container works in an interesting way:

When first launched, it initializes data from the user (you specified ```..._USER``` and ```..._PASSWORD``` in the **global** ```.env``` file)

If the user data in the .env file is changed, then the container attached to its volume will **not initialize the new user**, but will try to log in under the new data, which obviously will not work.

#### SOLUTION:

1. Delete the docker volume of the corresponding database container and run it again **(CAUTION, ALL DATA IN THE DB WILL BE DELETED)**

2. Specify old data in ```.env``` file

3. Try changing the data in the container via the terminal

### 3. Prod is not working at all

The project is written so that it works on the ```https``` protocol.

#### SOLUTION:

Make sure that you have correctly configured ```reverse proxying``` and ```ssl certificates``` on port ```81``` (**nginx proxy manage**)
