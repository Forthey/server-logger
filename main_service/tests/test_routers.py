import os
import sys
from unittest.mock import patch, AsyncMock

from PIL.ImageChops import offset
from fastapi.testclient import TestClient
import datetime

# Установка переменных окружения
os.environ.update({
    "MAIN_PORT": "8000",
    "MAIN_POSTGRES_USER": "test",
    "MAIN_POSTGRES_PASSWORD": "test",
    "MAIN_POSTGRES_DB": "test_db",
    "MAIN_POSTGRES_HOST": "localhost",
    "MAIN_POSTGRES_PORT": "5432",
    "SSO_HOST": "localhost",
    "SSO_PORT": "8001",
})

PROJECT_PATH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE_PATH = os.path.join(PROJECT_PATH, "source")
sys.path.insert(0, SOURCE_PATH)

from source.main import app
from source.routers import routers
from models.check_user_auth import AuthUser
from source.models.check_user_auth import get_current_user  # Импортируем реальную функцию
from schemas import UserSecureDTO

client = TestClient(app)
print(sys.path)

# directory.py
def test_get_directories_success():
    mock_result = [
        {"id": 1, "server_id": 1, "path": "/tmp", "created_at": datetime.datetime.now().isoformat()},
        {"id": 2, "server_id": 1, "path": "/var", "created_at": datetime.datetime.now().isoformat()}
    ]

    with patch("source.routers.directory.DirectoryQueries.get_directories", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_result
        params = {"server_id": 1, "offset": 0, "limit": 10}
        response = client.get("/dir/", params=params)

        assert response.status_code == 200
        assert len(response.json()) == 2
        print(response.json())
        assert response.json()[0]["path"] == "/tmp"
        mock_get.assert_awaited_once_with(1, 0, 10)


def test_get_directories_empty():
    mock_result = []
    with patch("source.routers.directory.DirectoryQueries.get_directories", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_result
        params = {"server_id": 1, "offset": 0, "limit": 10}
        response = client.get("/dir/", params=params)
        assert response.status_code == 200
        assert response.json() == []


def test_get_directories_pagination():
    mock_result = [
        {"id": 1, "server_id": 1, "path": "/path1", "created_at": datetime.datetime.now().isoformat()},
        {"id": 2, "server_id": 1, "path": "/path2", "created_at": datetime.datetime.now().isoformat()},
        {"id": 3, "server_id": 1, "path": "/path3", "created_at": datetime.datetime.now().isoformat()}
    ]
    with patch("source.routers.directory.DirectoryQueries.get_directories", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_result[1:3]
        params = {"server_id": 1, "offset": 1, "limit": 2}
        response = client.get("/dir/", params=params)

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert data[0]["id"] == 2
        assert data[1]["id"] == 3


def test_add_directories_success():
    mock_result = [1, 2, 3]
    with patch("source.routers.directory.DirectoryQueries.add_directories", new_callable=AsyncMock) as mock_add:
        mock_add.return_value = mock_result
        payload = [
            {"path": "/dir1", "server_id": 1},
            {"path": "/dir2", "server_id": 2},
            {"path": "/dir3", "server_id": 3}
        ]
        resource = client.post("/dir/", json=payload)
        assert resource.status_code == 200
        assert resource.json() == [1, 2, 3]


def test_add_directories_duplicate():
    with patch("source.routers.directory.DirectoryQueries.add_directories", new_callable=AsyncMock) as mock_add:
        mock_add.return_value = None
        payload = [
            {"server_id": 1, "path": "/duplicate"}
        ]
        response = client.post("/dir/", json=payload)

        assert response.status_code == 400


def test_add_directories_empty():
    payload = []
    response = client.post("/dir/", json=payload)
    assert response.status_code == 422


def test_add_directories_database_error():
    with patch("source.routers.directory.DirectoryQueries.add_directories", new_callable=AsyncMock) as mock_add:
        mock_add.return_value = None
        payload = [
            {"server_id": 1, "path": "/duplicate"}
        ]
        response = client.post("/dir/", json=payload)
        assert response.status_code == 400


def test_get_directory_events_success():
    mock_events = [
        {
            "id": 1,
            "directory_id": 1,
            "filename": "file1.txt",
            "line_number": 10,
            "created_at": "2023-01-01T12:00:00",
            "event_type": "created",
            "file_path": "/test/file1.txt",
            "timestamp": "2023-01-01T12:00:00"
        },
        {
            "id": 2,
            "directory_id": 1,
            "filename": "file2.txt",
            "line_number": 20,
            "created_at": "2023-01-01T12:05:00",
            "event_type": "modified",
            "file_path": "/test/file2.txt",
            "timestamp": "2023-01-01T12:05:00"
        }
    ]

    with patch("source.routers.directory.EventQueries.get_events", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_events
        response = client.get("/dir/1/events", params={"offset": 0, "limit": 10})

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2


def test_get_directory_events_empty():
    mock_events = []
    with patch("source.routers.directory.EventQueries.get_events", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_events
        response = client.get("/dir/1/events", params={"offset": 0, "limit": 10})

        assert response.status_code == 200
        assert response.json() == []


def test_get_directory_events_pagination():
    mock_events = [
        {"id": i,
         "directory_id": i,
         "filename": f"file{i}.txt",
         "line_number": i * 10,
         "created_at": "2023-01-01T12:05:00",
         "event_type": "modified",
         "file_path": f"/test/file{i}.txt",
         "timestamp": "2023-01-01T12:05:00"}
        for i in range(1, 11)
    ]

    with patch("source.routers.directory.EventQueries.get_events", new_callable=AsyncMock) as mock_get:
        # Запрашиваем вторую страницу (элементы 6-10)
        mock_get.return_value = mock_events[5:]
        response = client.get("/dir/1/events", params={"offset": 5, "limit": 5})

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 5
        assert data[0]["id"] == 6
        assert data[4]["id"] == 10


# def test_start_tracking_success():
#     mock_settings_id = 123
#     mock_user = UserSecureDTO(id=1, email="test@example.com", is_superuser=True)
#
#     async def override_get_current_user():
#         return mock_user
#
#     #app.dependency_overrides[get_current_user] = override_get_current_user
#
#     with patch(
#         "source.routers.directory.SettingsQueries.start_tracking_directory",
#         new_callable=AsyncMock
#     ) as mock_track:
#         mock_track.return_value = mock_settings_id
#
#         payload = {
#
#             "id":mock_user.id,
#             "email": mock_user.email,
#             "is_superuser": mock_user.is_superuser,
#             "directory_id": 1,
#             "keywords": ["test"],
#             "file_extensions": ["txt"]
#         }
#         response = client.post("/dir/track", json=payload)
#
#     #app.dependency_overrides.clear()
#
#     assert response.status_code == 200
#     assert response.json() == mock_settings_id


# def test_start_tracking_duplicate():
#     with patch("source.routers.directory.SettingsQueries.start_tracking_directory",
#                new_callable=AsyncMock) as mock_track:
#         mock_track.return_value = None
#         payload = {"directory_id": 1, "interval": 60}
#         response = client.post("/dir/track", json=payload)
#
#         assert response.status_code == 400
#         assert "already tracking" in response.json()["detail"]
#         mock_track.assert_awaited_once_with(1, payload)


def test_start_tracking_validation_error():
    invalid_payload = {"interval": 60}  # Пропущен directory_id
    response = client.post("/dir/track", json=invalid_payload)
    assert response.status_code == 422

    invalid_payload = {"directory_id": "string", "interval": 60}
    response = client.post("/dir/track", json=invalid_payload)
    assert response.status_code == 422

    invalid_payload = {"directory_id": 1, "interval": 0}
    response = client.post("/dir/track", json=invalid_payload)
    assert response.status_code == 422


# def test_get_tracking_directories_success():
#     mock_result = [
#         {
#             "id": 1,
#             "user_id": 1,
#             "directory_id": 1,
#             "interval": 60,
#             "created_at": "2023-01-01T00:00:00",
#             "path": "/tracked/path1",
#             "server_id": 1
#         },
#         {
#             "id": 2,
#             "user_id": 1,
#             "directory_id": 2,
#             "interval": 120,
#             "created_at": "2023-01-02T00:00:00",
#             "path": "/tracked/path2",
#             "server_id": 2
#         }
#     ]
#
#     with patch("source.routers.directory.SettingsQueries.get_tracking_directories", new_callable=AsyncMock) as mock_get:
#         mock_get.return_value = mock_result
#         params = {"offset": 0, "limit": 10}
#         response = client.get("/dir/track", params=params)
#
#         assert response.status_code == 200
#         data = response.json()
#         assert len(data) == 2
#         assert data[0]["path"] == "/tracked/path1"
#         assert data[1]["interval"] == 120


# def test_get_tracking_directories_empty():
#     mock_result = []
#
#     with patch("source.routers.directory.SettingsQueries.get_tracking_directories", new_callable=AsyncMock) as mock_get:
#         mock_get.return_value = mock_result
#         params = {"offset": 0, "limit": 10}
#         response = client.get("/dir/track", params=params)
#
#         assert response.status_code == 200
#         assert response.json() == []


# def test_get_tracking_directories_pagination():
#     mock_result = [
#         {"id": i, "user_id": 1, "directory_id": i, "interval": 60,
#          "created_at": "2023-01-01T00:00:00", "path": f"/path/{i}", "server_id": 1}
#         for i in range(1, 6)
#     ]
#
#     with patch("source.routers.directory.SettingsQueries.get_tracking_directories", new_callable=AsyncMock) as mock_get:
#         # Запрашиваем вторую страницу
#         mock_get.return_value = mock_result[2:4]
#         params = {"offset": 2, "limit": 2}
#         response = client.get("/dir/track", params=params)
#
#         assert response.status_code == 200
#         data = response.json()
#         assert len(data) == 2
#         assert data[0]["id"] == 3
#         assert data[1]["directory_id"] == 4
#         mock_get.assert_awaited_once_with(1, 2, 2)


# server.py
def test_get_servers_success():
    mock_servers = [
        {"ip_address": "test1", "is_active": True, "created_at": datetime.datetime.now().isoformat()}
    ]
    with patch("routers.server.ServerQueries.get_servers", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_servers
        params = {"offset": 0, "limit": 10}
        response = client.get("/server/", params=params)
        assert response.status_code == 200
        assert response.json() == mock_servers


def test_ger_servers_empty():
    mock_servers = []
    with patch("routers.server.ServerQueries.get_servers", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_servers
        params = {"offset": 0, "limit": 10}
        response = client.get("/server/", params=params)
        assert response.status_code == 200
        assert response.json() == []


def test_ger_servers_pagination():
    mock_servers = [
        {"ip_address": "test1", "is_active": True, "created_at": datetime.datetime.now().isoformat()},
        {"ip_address": "test2", "is_active": True, "created_at": datetime.datetime.now().isoformat()},
        {"ip_address": "test3", "is_active": True, "created_at": datetime.datetime.now().isoformat()}
    ]
    with patch("routers.server.ServerQueries.get_servers", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_servers[2:3]
        params = {"offset": 2, "limit": 1}
        response = client.get("/server/", params=params)
        assert response.status_code == 200
        assert len(response.json()) == 1
        assert response.json()[0]["ip_address"] == "test3"


def test_get_server_id_success():
    mock_server = {
        "ip_address": "test1",
        "is_active": True,
        "created_at": datetime.datetime.now().isoformat()
    }

    with patch("routers.server.ServerQueries.get_one_server", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_server

        response = client.get("/server/1")

        assert response.status_code == 200
        assert response.json() == mock_server


def test_get_server_id_none():
    with patch("routers.server.ServerQueries.get_one_server", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = None

        response = client.get("/server/1")

        assert response.status_code == 404


# temp.py
def test_add_server_success():
    mock_server = 123
    with patch("routers.tmp.ServerQueries.add_server", new_callable=AsyncMock) as mock_add:
        mock_add.return_value = mock_server
        payload = {
            "ip_address": "test1",
            "is_active": True
        }
        response = client.post("/tmp/add_server", json=payload)
        assert response.status_code == 200
        assert response.json() == mock_server


def test_add_server_duplicate():
    with patch("routers.tmp.ServerQueries.add_server", new_callable=AsyncMock) as mock_add:
        mock_add.return_value = None
        payload = {
            "ip_address": "test1",
            "is_active": True
        }
        response = client.post("/tmp/add_server", json=payload)
        assert response.status_code == 400


def test_add_server_invalid_payload():
    mock_server = 123
    with patch("routers.tmp.ServerQueries.add_server", new_callable=AsyncMock) as mock_add:
        mock_add.return_value = mock_server
        payload = {
            # "ip_address": "test1",
            "is_active": True
        }
        response = client.post("/tmp/add_server", json=payload)
        assert response.status_code == 422


def test_add_event_success():
    mock_event = 123
    with patch("routers.tmp.EventQueries.add_event", new_callable=AsyncMock) as mock_add:
        mock_add.return_value = mock_event
        payload = {
            "directory_id": 1,
            "filename": "test",
            "line_number": 10
        }
        response = client.post("/tmp/add_event", json=payload)
        assert response.status_code == 200
        assert response.json() == mock_event


def test_add_event_duplicate():
    with patch("routers.tmp.EventQueries.add_event", new_callable=AsyncMock) as mock_add:
        mock_add.return_value = None
        payload = {
            "directory_id": 1,
            "filename": "test",
            "line_number": 10
        }
        response = client.post("/tmp/add_event", json=payload)
        assert response.status_code == 400


def test_add_event_invalid_payload():
    mock_event = 123
    with patch("routers.tmp.EventQueries.add_event", new_callable=AsyncMock) as mock_add:
        mock_add.return_value = mock_event
        payload = {
            # "directory_id": 1,
            "filename": "test",
            "line_number": 10
        }
        response = client.post("/tmp/add_event", json=payload)
        assert response.status_code == 422
