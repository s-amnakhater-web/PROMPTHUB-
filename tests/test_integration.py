import sys
from pathlib import Path

import pytest

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from app import create_app
from models.database import get_db


@pytest.fixture
def app(tmp_path):

    return create_app(
        "testing",
        {
            "DATABASE": tmp_path / "integration.db",
            "SECRET_KEY": "integration-test-key"
        }
    )


@pytest.fixture
def client(app):

    return app.test_client()


def register(client, email="student@example.com"):

    return client.post(
        "/register",
        data={
            "name": "Test Student",
            "email": email,
            "password": "TestPassword123"
        }
    )


def login(client, email="student@example.com"):

    return client.post(
        "/login",
        data={
            "email": email,
            "password": "TestPassword123"
        }
    )


def create_prompt(app, client, status="published"):

    response = client.post(
        "/create",
        data={
            "title": "Python Learning",
            "body": "Explain Python programming",
            "category_id": "1",
            "status": status,
            "tags": "python, education"
        }
    )

    assert response.status_code == 302

    with app.app_context():

        row = get_db().execute(
            "SELECT id FROM prompts ORDER BY id DESC LIMIT 1"
        ).fetchone()

        assert row is not None

        return row["id"]


def test_registration_and_login(client):

    assert register(client).status_code == 302
    assert login(client).status_code == 302

    response = client.get("/dashboard")

    assert response.status_code == 200


def test_duplicate_registration(client):

    register(client)

    response = register(client)

    assert response.status_code == 200
    assert b"Email already registered" in response.data


def test_logout(client):

    register(client)
    login(client)

    assert client.post("/logout").status_code == 302

    assert client.get("/dashboard").status_code == 302


def test_create_and_search_prompt(app, client):

    register(client)
    login(client)

    create_prompt(app, client)

    response = client.get("/library?q=Python")

    assert response.status_code == 200
    assert b"Python Learning" in response.data


def test_private_draft(app, client):

    register(client)
    login(client)

    prompt_id = create_prompt(app, client, "draft")

    client.post("/logout")

    response = client.get(f"/export/{prompt_id}")

    assert response.status_code == 404


def test_export_prompt(app, client):

    register(client)
    login(client)

    prompt_id = create_prompt(app, client)

    response = client.get(f"/export/{prompt_id}")

    assert response.status_code == 200
    assert response.mimetype == "text/plain"
    assert b"Explain Python programming" in response.data


def test_duplicate_prompt(app, client):

    register(client)
    login(client)

    prompt_id = create_prompt(app, client)

    response = client.post(f"/duplicate/{prompt_id}")

    assert response.status_code == 302

    with app.app_context():

        row = get_db().execute(
            "SELECT * FROM prompts ORDER BY id DESC LIMIT 1"
        ).fetchone()

        assert row["id"] != prompt_id
        assert row["status"] == "draft"


def test_fork_prompt(app, client):

    register(client)
    login(client)

    prompt_id = create_prompt(app, client)

    client.post("/logout")

    register(client, "second@example.com")
    login(client, "second@example.com")

    response = client.post(f"/fork/{prompt_id}")

    assert response.status_code == 302

    with app.app_context():

        row = get_db().execute(
            "SELECT * FROM prompts ORDER BY id DESC LIMIT 1"
        ).fetchone()

        assert row["id"] != prompt_id
        assert row["status"] == "draft"


def test_prompt_history(app, client):

    register(client)
    login(client)

    prompt_id = create_prompt(app, client)

    response = client.get(f"/history/{prompt_id}")

    assert response.status_code == 200
