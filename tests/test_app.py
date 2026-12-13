import pytest

import app as app_module


@pytest.fixture
def client():
    app_module.tasks.clear()
    app_module.next_id = 1
    return app_module.app.test_client()


def test_home(client):
    assert client.get("/").status_code == 200


def test_add_and_list(client):
    r = client.post("/tasks", json={"title": "Buy milk"})
    assert r.status_code == 201
    assert r.get_json() == {"id": 1, "title": "Buy milk"}
    assert client.get("/tasks").get_json() == [{"id": 1, "title": "Buy milk"}]


def test_title_required(client):
    assert client.post("/tasks", json={}).status_code == 400
