def test_project_crud_flow(client, auth_headers):
    create_response = client.post(
        "/api/projects",
        json={
            "name": "Project One",
            "description": "Initial description",
            "target_platform": "NovelAI",
            "content_type": "illustration",
            "status": "draft",
        },
        headers=auth_headers,
    )
    create_payload = create_response.get_json()
    project_id = create_payload["data"]["id"]

    assert create_response.status_code == 201
    assert create_payload["data"]["name"] == "Project One"

    list_response = client.get("/api/projects", headers=auth_headers)
    list_payload = list_response.get_json()

    assert list_response.status_code == 200
    assert len(list_payload["data"]) == 1
    assert list_payload["data"][0]["id"] == project_id

    detail_response = client.get(f"/api/projects/{project_id}", headers=auth_headers)
    detail_payload = detail_response.get_json()

    assert detail_response.status_code == 200
    assert detail_payload["data"]["description"] == "Initial description"

    update_response = client.put(
        f"/api/projects/{project_id}",
        json={"name": "Project Updated", "status": "active"},
        headers=auth_headers,
    )
    update_payload = update_response.get_json()

    assert update_response.status_code == 200
    assert update_payload["data"]["name"] == "Project Updated"
    assert update_payload["data"]["status"] == "active"

    delete_response = client.delete(f"/api/projects/{project_id}", headers=auth_headers)
    delete_payload = delete_response.get_json()

    assert delete_response.status_code == 200
    assert delete_payload["message"] == "Project deleted"

    missing_response = client.get(f"/api/projects/{project_id}", headers=auth_headers)
    assert missing_response.status_code == 404


def test_projects_requires_authentication(client):
    response = client.get("/api/projects")

    payload = response.get_json()

    assert response.status_code == 401
    assert payload["message"] == "Authorization header is required"
