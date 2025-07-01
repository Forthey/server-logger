import os
import sys
from datetime import datetime
from unittest.mock import patch, AsyncMock

from fastapi.testclient import TestClient

PROJECT_PATH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE_PATH = os.path.join(PROJECT_PATH, "source")
sys.path.insert(0, SOURCE_PATH)

from source.main import app
import models.check_user_auth as auth
from schemas import UserSecureDTO


def override_get_current_user() -> UserSecureDTO:
    return UserSecureDTO(id=1, email="test@example.com", is_superuser=True)


app.dependency_overrides[auth.get_current_user] = override_get_current_user

client = TestClient(app)
HEADER_NAME = "Authorization"


def test_get_directories_success():
    mock_result = [
        {"id": 1, "server_id": 1, "path": "/tmp", "created_at": datetime.now().isoformat()},
        {"id": 2, "server_id": 1, "path": "/var", "created_at": datetime.now().isoformat()}
    ]

    with patch("source.routers.directory.DirectoryQueries.get_directories", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_result

        params = {"server_id": 1, "offset": 0, "limit": 10}
        response = client.get("/dirs", params=params, headers={HEADER_NAME: "Bearer abc"})

        assert response.status_code == 200
        assert len(response.json()) == 2
        assert response.json()[0]["path"] == "/tmp"


def test_get_directories_empty():
    mock_result = []
    with patch("source.routers.directory.DirectoryQueries.get_directories", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_result
        params = {"server_id": 1, "offset": 0, "limit": 10}
        response = client.get("/dirs", params=params, headers={HEADER_NAME: "Bearer abc"})
        assert response.status_code == 200
        assert response.json() == []


def test_get_directories_pagination():
    mock_result = [
        {"id": 1, "server_id": 1, "path": "/path1", "created_at": datetime.now().isoformat()},
        {"id": 2, "server_id": 1, "path": "/path2", "created_at": datetime.now().isoformat()},
        {"id": 3, "server_id": 1, "path": "/path3", "created_at": datetime.now().isoformat()}
    ]
    with patch("source.routers.directory.DirectoryQueries.get_directories", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_result[1:3]
        params = {"server_id": 1, "offset": 1, "limit": 2}
        response = client.get("/dirs", params=params, headers={HEADER_NAME: "Bearer abc"})

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert data[0]["id"] == 2
        assert data[1]["id"] == 3


def test_add_directory_success():
    mock_result = {"path": "/path1", "id": 1, "server_id": 1, "created_at": datetime.now().isoformat()}
    with patch("source.routers.directory.DirectoryQueries.add_directory", new_callable=AsyncMock) as mock_add:
        mock_add.return_value = mock_result
        payload = {"path": "/dir1", "server_id": 1}
        resource = client.post("/dir", json=payload, headers={HEADER_NAME: "Bearer abc"})
        assert resource.status_code == 200
        assert resource.json() == mock_result


def test_add_directory_duplicate():
    with patch("source.routers.directory.DirectoryQueries.add_directory", new_callable=AsyncMock) as mock_add:
        mock_add.return_value = None
        payload = [
            {"server_id": 1, "path": "/duplicate"}
        ]
        response = client.post("/dir", json=payload, headers={HEADER_NAME: "Bearer abc"})

        assert response.status_code == 422


def test_add_directory_empty():
    with patch("routers.directory.DirectoryQueries.add_directory", new_callable=AsyncMock) as mock_add:
        mock_add.return_value = 1
        payload = None
        response = client.post("/dir/", json=payload, headers={HEADER_NAME: "Bearer abc"})
        assert response.status_code == 422


def test_add_directory_invalid_payload():
    invalid_payload = {"path": "test"}
    response = client.post("/dir", json=invalid_payload, headers={HEADER_NAME: "Bearer abc"})
    assert response.status_code == 422
    invalid_payload = {"server_id": 1}
    response = client.post("/dir", json=invalid_payload, headers={HEADER_NAME: "Bearer abc"})
    assert response.status_code == 422


def test_add_directory_database_error():
    with patch("source.routers.directory.DirectoryQueries.add_directories", new_callable=AsyncMock) as mock_add:
        mock_add.return_value = None
        payload = [
            {"server_id": 1, "path": "/duplicate"}
        ]
        response = client.post("/dir", json=payload, headers={HEADER_NAME: "Bearer abc"})
        assert response.status_code == 422


def test_add_directories_success():
    mock_result = [
        {"path": "/path1", "id": 1, "server_id": 1, "created_at": datetime.now().isoformat()},
        {"path": "/path2", "id": 2, "server_id": 2, "created_at": datetime.now().isoformat()}
    ]
    with patch("source.routers.directory.DirectoryQueries.add_directories", new_callable=AsyncMock) as mock_add:
        mock_add.return_value = mock_result
        payload = [{"path": "/dir1", "server_id": 1}, {"path": "/dir2", "server_id": 2}]
        resource = client.post("/dirs", json=payload, headers={HEADER_NAME: "Bearer abc"})
        assert resource.status_code == 200
        assert resource.json() == mock_result


def test_add_directories_duplicate():
    with patch("source.routers.directory.DirectoryQueries.add_directories", new_callable=AsyncMock) as mock_add:
        mock_add.return_value = None
        payload = [
            {"server_id": 1, "path": "/duplicate"}
        ]
        response = client.post("/dirs", json=payload, headers={HEADER_NAME: "Bearer abc"})

        assert response.status_code == 422


def test_add_directories_empty():
    with patch("routers.directory.DirectoryQueries.add_directories", new_callable=AsyncMock) as mock_add:
        mock_add.return_value = 1
        payload = None
        response = client.post("/dirs", json=payload, headers={HEADER_NAME: "Bearer abc"})
        assert response.status_code == 422


def test_add_directories_invalid_payload():
    invalid_payload = {"path": "test"}
    response = client.post("/dirs", json=invalid_payload, headers={HEADER_NAME: "Bearer abc"})
    assert response.status_code == 422
    invalid_payload = {"server_id": 1}
    response = client.post("/dirs", json=invalid_payload, headers={HEADER_NAME: "Bearer abc"})
    assert response.status_code == 422


def test_add_directories_database_error():
    with patch("source.routers.directory.DirectoryQueries.add_directories", new_callable=AsyncMock) as mock_add:
        mock_add.return_value = None
        payload = [
            {"server_id": 1, "path": "/duplicate"}
        ]
        response = client.post("/dirs", json=payload, headers={HEADER_NAME: "Bearer abc"})
        assert response.status_code == 422


def test_get_directory_events_success():
    mock_events = [
        {
            "id": 1,
            "directory_id": 1,
            "filename": "file1.txt",
            "line_number": 10,
            "created_at": datetime.now().isoformat(),
        },
        {
            "id": 2,
            "directory_id": 1,
            "filename": "file2.txt",
            "line_number": 20,
            "created_at": datetime.now().isoformat(),
        }
    ]

    with patch("source.routers.directory.EventQueries.get_events", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_events
        response = client.get("/dir/1/events", params={"directory_id": 1, "offset": 0, "limit": 10},
                              headers={HEADER_NAME: "Bearer abc"})

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2


def test_get_directory_events_empty():
    mock_events = []
    with patch("source.routers.directory.EventQueries.get_events", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_events
        response = client.get("/dir/1/events", params={"offset": 0, "limit": 10}, headers={HEADER_NAME: "Bearer abc"})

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
        response = client.get("/dir/1/events", params={"offset": 5, "limit": 5}, headers={HEADER_NAME: "Bearer abc"})

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 5
        assert data[0]["id"] == 6
        assert data[4]["id"] == 10


def test_start_tracking_success():
    mock_settings_id = 123
    with patch("source.routers.directory.SettingsQueries.start_tracking_directory",
               new_callable=AsyncMock) as mock_track:
        mock_track.return_value = mock_settings_id

        payload = {
            "directory_id": 1,
            "keywords": ["test"],
            "file_extensions": ["txt"]
        }
        response = client.post("/dir/track", json=payload, headers={HEADER_NAME: "Bearer abc"})
    assert response.status_code == 200
    assert response.json() == mock_settings_id


def test_start_tracking_duplicate():
    with patch("source.routers.directory.SettingsQueries.start_tracking_directory",
               new_callable=AsyncMock) as mock_track:
        mock_track.return_value = None

        payload = {
            "directory_id": 1,
            "file_extensions": ["txt"],
            "keywords": ["test"]

        }
        response = client.post("/dir/track", json=payload, headers={HEADER_NAME: "Bearer abc"})

        assert response.status_code == 400
        assert "already tracking" in response.json()["detail"]


def test_start_tracking_validation_error():
    invalid_payload = {"interval": 60}
    response = client.post("/dir/track", json=invalid_payload, headers={HEADER_NAME: "Bearer abc"})
    assert response.status_code == 422

    invalid_payload = {"directory_id": "string", "interval": 60}
    response = client.post("/dir/track", json=invalid_payload, headers={HEADER_NAME: "Bearer abc"})
    assert response.status_code == 422

    invalid_payload = {"directory_id": 1, "interval": 0}
    response = client.post("/dir/track", json=invalid_payload, headers={HEADER_NAME: "Bearer abc"})
    assert response.status_code == 422


def test_get_tracking_directories_success():
    mock_result = [
        {
            "directory": {
                "created_at": datetime.now().isoformat(),
                "id": 1,
                "path": "/test",
                "server_id": 1
            },
            "id": 1,
            "created_at": datetime.now().isoformat(),
            "directory_id": 1,
            "file_extensions": ["txt"],
            "keywords": ["test"]
        },
        {
            "directory": {
                "created_at": datetime.now().isoformat(),
                "id": 2,
                "path": "/test2",
                "server_id": 2
            },
            "id": 2,
            "created_at": datetime.now().isoformat(),
            "directory_id": 2,
            "file_extensions": ["txt"],
            "keywords": ["test"]
        }
    ]

    with patch("source.routers.directory.SettingsQueries.get_tracking_directories", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_result
        params = {"server_id": 1, "offset": 0, "limit": 10}
        response = client.get("/dir/track", params=params, headers={HEADER_NAME: "Bearer abc"})

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2


def test_get_tracking_directories_empty():
    mock_result = []

    with patch("source.routers.directory.SettingsQueries.get_tracking_directories", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_result
        params = {"offset": 0, "limit": 10}
        response = client.get("/dir/track", params=params, headers={HEADER_NAME: "Bearer abc"})

        assert response.status_code == 200
        assert response.json() == []


def test_get_tracking_directories_pagination():
    mock_result = [
        {
            "directory": {
                "created_at": datetime.now().isoformat(),
                "id": i,
                "path": f"/test{i}",
                "server_id": i
            },
            "id": i,
            "created_at": datetime.now().isoformat(),
            "directory_id": i,
            "file_extensions": ["txt"],
            "keywords": [f"test{i}"]
        }
        for i in range(1, 6)
    ]

    with patch("source.routers.directory.SettingsQueries.get_tracking_directories", new_callable=AsyncMock) as mock_get:
        # Запрашиваем вторую страницу
        mock_get.return_value = mock_result[2:4]
        params = {"server_id": 1, "offset": 2, "limit": 2}
        response = client.get("/dir/track", params=params, headers={HEADER_NAME: "Bearer abc"})

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert data[0]["id"] == 3
        assert data[1]["directory_id"] == 4


# server.py
def test_get_servers_success():
    mock_servers = [
        {"id": 1, "ip_address": "test1", "is_active": True, "created_at": datetime.now().isoformat()}
    ]
    with patch("routers.server.ServerQueries.get_servers", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_servers
        params = {"server_id": 1}
        response = client.get("/servers", params=params, headers={HEADER_NAME: "Bearer abc"})
        assert response.status_code == 200
        assert response.json() == mock_servers


def test_ger_servers_empty():
    mock_servers = []
    with patch("routers.server.ServerQueries.get_servers", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_servers
        params = {"offset": 0, "limit": 10}
        response = client.get("/servers", params=params, headers={HEADER_NAME: "Bearer abc"})
        assert response.status_code == 200
        assert response.json() == []


def test_get_servers_pagination():
    mock_servers = [
        {"id": 1, "ip_address": "test1", "is_active": True, "created_at": datetime.now().isoformat()},
        {"id": 2, "ip_address": "test2", "is_active": True, "created_at": datetime.now().isoformat()},
        {"id": 3, "ip_address": "test3", "is_active": True, "created_at": datetime.now().isoformat()}
    ]
    with patch("routers.server.ServerQueries.get_servers", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_servers[2:3]
        params = {"offset": 2, "limit": 1}
        response = client.get("/servers", params=params, headers={HEADER_NAME: "Bearer abc"})
        assert response.status_code == 200
        assert len(response.json()) == 1
        assert response.json()[0]["ip_address"] == "test3"


# 11111111111111
def test_get_server_id_success():
    mock_server = {
        "id": 1,
        "ip_address": "test1",
        "is_active": True,
        "created_at": datetime.now().isoformat()
    }

    with patch("routers.server.ServerQueries.get_one_server", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_server
        params = {"server_id": 1}
        response = client.get("/server", params=params, headers={HEADER_NAME: "Bearer abc"})

        assert response.status_code == 200
        assert response.json() == mock_server


def test_get_server_id_none():
    with patch("routers.server.ServerQueries.get_one_server", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = None
        params = {"server_id": 1}
        response = client.get("/server", params=params, headers={HEADER_NAME: "Bearer abc"})

        assert response.status_code == 404


def test_get_server_invalid_params():
    with patch("routers.server.ServerQueries.get_one_server", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = None
        params = {}
        response = client.get("/server", params=params, headers={HEADER_NAME: "Bearer abc"})

        assert response.status_code == 422


# temp.py

def test_add_server_success():
    mock_server = {
        "ip_address": "123",
        "is_active": True,
        "id": 1,
        "created_at": datetime.now().isoformat()
    }
    with patch("routers.tmp.ServerQueries.add_server", new_callable=AsyncMock) as mock_add:
        mock_add.return_value = mock_server
        payload = {
            "ip_address": "test1",
            "is_active": True
        }
        response = client.post("/tmp/add_server", json=payload, headers={HEADER_NAME: "Bearer abc"})
        assert response.status_code == 200
        assert response.json() == mock_server


def test_add_server_duplicate():
    with patch("routers.tmp.ServerQueries.add_server", new_callable=AsyncMock) as mock_add:
        mock_add.return_value = None
        payload = {
            "ip_address": "test1",
            "is_active": True
        }
        response = client.post("/tmp/add_server", json=payload, headers={HEADER_NAME: "Bearer abc"})
        assert response.status_code == 422


def test_add_server_invalid_payload():
    invalid_payload = {
        "is_active": True
    }
    response = client.post("/tmp/add_server", json=invalid_payload, headers={HEADER_NAME: "Bearer abc"})
    assert response.status_code == 422

    invalid_payload = {
        "id_address": "test"
    }
    response = client.post("/tmp/add_server", json=invalid_payload, headers={HEADER_NAME: "Bearer abc"})
    assert response.status_code == 422

    invalid_payload = {
        "id_address": "",
        "is_active": True
    }
    response = client.post("/tmp/add_server", json=invalid_payload, headers={HEADER_NAME: "Bearer abc"})
    assert response.status_code == 422


def test_add_event_success():
    mock_event = {
        "directory_id": 1,
        "filename": "test",
        "line_number": 10,
        "id": 1,
        "created_at": datetime.now().isoformat()
    }
    with patch("routers.tmp.EventQueries.add_event", new_callable=AsyncMock) as mock_add:
        mock_add.return_value = mock_event
        payload = {
            "directory_id": 1,
            "filename": "test",
            "line_number": 10
        }
        response = client.post("/tmp/add_event", json=payload, headers={HEADER_NAME: "Bearer abc"})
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
        response = client.post("/tmp/add_event", json=payload, headers={HEADER_NAME: "Bearer abc"})
        assert response.status_code == 422


def test_add_event_invalid_payload():
    invalid_payload = {
        # "directory_id": 1,
        "filename": "test",
        "line_number": 10
    }
    response = client.post("/tmp/add_event", json=invalid_payload, headers={HEADER_NAME: "Bearer abc"})
    assert response.status_code == 422
    invalid_payload = {
        "directory_id": 1,
        # "filename": "test",
        "line_number": 10
    }
    response = client.post("/tmp/add_event", json=invalid_payload, headers={HEADER_NAME: "Bearer abc"})
    assert response.status_code == 422
    invalid_payload = {
        "directory_id": 1,
        "filename": "test"
        # "line_number": 10
    }
    response = client.post("/tmp/add_event", json=invalid_payload, headers={HEADER_NAME: "Bearer abc"})
    assert response.status_code == 422

