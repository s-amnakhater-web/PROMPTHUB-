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
        "/new",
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


def login_reader(client):
    client.post("/logout")
    assert register(client, "reader@example.com").status_code == 302
    assert login(client, "reader@example.com").status_code == 302


def test_workbench_and_variables(app, client):
    register(client)
    login(client)
    pid = create_prompt(app, client)

    response = client.get(f"/workbench/{pid}")
    assert response.status_code == 200

    response = client.get(f"/variables/{pid}")
    assert response.status_code == 200
    assert "variables" in response.get_json()


def test_rating_update(app, client):
    register(client)
    login(client)
    pid = create_prompt(app, client)

    login_reader(client)

    assert client.post(
        f"/rate/{pid}", data={"score": 4}
    ).status_code == 302

    assert client.post(
        f"/rate/{pid}", data={"score": 5}
    ).status_code == 302

    with app.app_context():
        rows = get_db().execute(
            "SELECT score FROM ratings WHERE prompt_id = ?",
            (pid,)
        ).fetchall()

        assert len(rows) == 1
        assert rows[0]["score"] == 5


def test_bookmark_lifecycle(app, client):
    register(client)
    login(client)
    pid = create_prompt(app, client)

    login_reader(client)

    assert client.post(f"/bookmark/{pid}").status_code == 302
    assert client.post(f"/bookmark/{pid}").status_code == 302

    with app.app_context():
        rows = get_db().execute(
            "SELECT id FROM bookmarks WHERE prompt_id = ?",
            (pid,)
        ).fetchall()

        assert len(rows) == 1
        bid = rows[0]["id"]

    response = client.get("/bookmarks")
    assert response.status_code == 200
    assert b"Python Learning" in response.data

    assert client.post(
        f"/bookmarks/remove/{bid}"
    ).status_code == 302

    with app.app_context():
        assert get_db().execute(
            "SELECT id FROM bookmarks WHERE id = ?",
            (bid,)
        ).fetchone() is None


def test_collection_lifecycle(app, client):
    register(client)
    login(client)
    pid = create_prompt(app, client)

    login_reader(client)
    client.post(f"/bookmark/{pid}")

    assert client.post(
        "/collections/create",
        data={"name": "Study", "description": "Study prompts"}
    ).status_code == 302

    with app.app_context():
        db = get_db()
        cid = db.execute(
            "SELECT id FROM collections WHERE name = 'Study'"
        ).fetchone()["id"]

        bid = db.execute(
            "SELECT id FROM bookmarks WHERE prompt_id = ?",
            (pid,)
        ).fetchone()["id"]

    data = {"collection_id": cid, "bookmark_id": bid}

    assert client.post(
        "/collections/add", data=data
    ).status_code == 302

    with app.app_context():
        assert get_db().execute(
            "SELECT * FROM collection_items WHERE collection_id = ?",
            (cid,)
        ).fetchone() is not None

    assert client.post(
        f"/collections/rename/{cid}",
        data={"name": "Updated Study"}
    ).status_code == 302

    with app.app_context():
        row = get_db().execute(
            "SELECT name FROM collections WHERE id = ?", (cid,)
        ).fetchone()
        assert row["name"] == "Updated Study"

    assert client.post(
        "/collections/remove", data=data
    ).status_code == 302

    with app.app_context():
        assert get_db().execute(
            "SELECT * FROM collection_items WHERE collection_id = ?",
            (cid,)
        ).fetchone() is None

    assert client.post(
        f"/collections/delete/{cid}"
    ).status_code == 302

    with app.app_context():
        assert get_db().execute(
            "SELECT id FROM collections WHERE id = ?", (cid,)
        ).fetchone() is None


def test_report_and_member_permissions(app, client):
    register(client)
    login(client)
    pid = create_prompt(app, client)

    login_reader(client)

    assert client.post(
        f"/report/{pid}", data={"reason": "Test report"}
    ).status_code == 302

    assert client.post(
        f"/report/{pid}", data={"reason": "Duplicate report"}
    ).status_code == 302

    with app.app_context():
        rows = get_db().execute(
            "SELECT * FROM reports WHERE prompt_id = ?",
            (pid,)
        ).fetchall()

        assert len(rows) == 1
        assert rows[0]["status"] == "pending"
        rid = rows[0]["id"]

    assert client.get("/admin/reports").status_code == 403

    assert client.post(
        f"/admin/reports/{rid}", data={"action": "hide"}
    ).status_code == 403

