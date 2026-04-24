def _create_project(client, auth_headers):
    response = client.post(
        "/api/projects",
        json={"name": "Project One"},
        headers=auth_headers,
    )
    return response.get_json()["data"]


def _create_character(client, auth_headers):
    response = client.post(
        "/api/characters",
        json={"name": "Hero"},
        headers=auth_headers,
    )
    return response.get_json()["data"]


def test_project_character_attach_list_and_delete(client, auth_headers):
    project = _create_project(client, auth_headers)
    character = _create_character(client, auth_headers)

    attach_response = client.post(
        f"/api/projects/{project['id']}/characters",
        json={"character_id": character["id"], "alias": "Lead Hero"},
        headers=auth_headers,
    )
    attach_payload = attach_response.get_json()
    relation_id = attach_payload["data"]["id"]

    assert attach_response.status_code == 201
    assert attach_payload["data"]["alias"] == "Lead Hero"
    assert attach_payload["data"]["character"]["name"] == "Hero"

    list_response = client.get(f"/api/projects/{project['id']}/characters", headers=auth_headers)
    list_payload = list_response.get_json()

    assert list_response.status_code == 200
    assert len(list_payload["data"]) == 1
    assert list_payload["data"][0]["id"] == relation_id

    delete_response = client.delete(
        f"/api/projects/{project['id']}/characters/{relation_id}",
        headers=auth_headers,
    )
    delete_payload = delete_response.get_json()

    assert delete_response.status_code == 200
    assert delete_payload["message"] == "Project character relation deleted"

    empty_list_response = client.get(f"/api/projects/{project['id']}/characters", headers=auth_headers)
    empty_list_payload = empty_list_response.get_json()

    assert empty_list_response.status_code == 200
    assert empty_list_payload["data"] == []


def test_project_character_duplicate_attach_returns_400(client, auth_headers):
    project = _create_project(client, auth_headers)
    character = _create_character(client, auth_headers)

    client.post(
        f"/api/projects/{project['id']}/characters",
        json={"character_id": character["id"]},
        headers=auth_headers,
    )

    response = client.post(
        f"/api/projects/{project['id']}/characters",
        json={"character_id": character["id"]},
        headers=auth_headers,
    )

    payload = response.get_json()

    assert response.status_code == 400
    assert payload["message"] == "Character already attached to project"
