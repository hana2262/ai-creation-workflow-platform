import pytest
from sqlalchemy.pool import StaticPool

from app import create_app
from infra import db


@pytest.fixture
def app():
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite://",
            "SQLALCHEMY_ENGINE_OPTIONS": {
                "connect_args": {"check_same_thread": False},
                "poolclass": StaticPool,
            },
            "REDIS_URL": "redis://localhost:0/0",
            "SECRET_KEY": "test-secret-key",
            "AUTH_TOKEN_EXPIRES_IN": 3600,
        }
    )

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def user_payload():
    return {"username": "tester", "password": "secret123"}


@pytest.fixture
def registered_user(client, user_payload):
    response = client.post("/api/auth/register", json=user_payload)
    assert response.status_code == 201
    return response.get_json()["data"]["user"]


@pytest.fixture
def access_token(client, registered_user, user_payload):
    response = client.post("/api/auth/login", json=user_payload)
    assert response.status_code == 200
    return response.get_json()["data"]["access_token"]


@pytest.fixture
def auth_headers(access_token):
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture
def create_project(client, auth_headers):
    def _create_project(**overrides):
        payload = {
            "name": "Demo Project",
            "description": "A storyboard test project",
            "target_platform": "novelai",
            "content_type": "illustration",
            "status": "draft",
        }
        payload.update(overrides)
        response = client.post("/api/projects", json=payload, headers=auth_headers)
        assert response.status_code == 201
        return response.get_json()["data"]

    return _create_project


@pytest.fixture
def create_character(client, auth_headers):
    counter = {"value": 0}

    def _create_character(**overrides):
        counter["value"] += 1
        payload = {
            "name": f"Character {counter['value']}",
            "appearance_traits": "silver hair, blue eyes, slim build",
            "platform_prompt_map_json": {"novelai": "silver hair, blue eyes"},
        }
        payload.update(overrides)
        response = client.post("/api/characters", json=payload, headers=auth_headers)
        assert response.status_code == 201
        return response.get_json()["data"]

    return _create_character


@pytest.fixture
def create_template(client):
    counter = {"value": 0}

    def _create_template(**overrides):
        counter["value"] += 1
        payload = {
            "type": "style",
            "name": f"Template {counter['value']}",
            "gender_scope": "all",
            "prompt_fragment": "cinematic lighting",
            "thumbnail_url": "",
            "platform_scope": "novelai,gpt-image",
            "tags": "cinematic,dramatic",
        }
        payload.update(overrides)
        response = client.post("/api/templates", json=payload)
        assert response.status_code == 201
        return response.get_json()["data"]

    return _create_template


@pytest.fixture
def attach_character_to_project(client, auth_headers):
    def _attach(project_id: int, character_id: int, alias: str | None = None):
        payload = {"character_id": character_id}
        if alias is not None:
            payload["alias"] = alias
        response = client.post(
            f"/api/projects/{project_id}/characters",
            json=payload,
            headers=auth_headers,
        )
        assert response.status_code == 201
        return response.get_json()["data"]

    return _attach
