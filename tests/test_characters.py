def test_character_crud_flow(client, auth_headers):
    create_response = client.post(
        "/api/characters",
        json={
            "name": "Hero",
            "appearance_traits": "silver hair, blue eyes",
            "platform_prompt_map_json": {"NovelAI": "hero prompt"},
        },
        headers=auth_headers,
    )
    create_payload = create_response.get_json()
    character_id = create_payload["data"]["id"]

    assert create_response.status_code == 201
    assert create_payload["data"]["name"] == "Hero"

    list_response = client.get("/api/characters", headers=auth_headers)
    list_payload = list_response.get_json()

    assert list_response.status_code == 200
    assert len(list_payload["data"]) == 1
    assert list_payload["data"][0]["id"] == character_id

    detail_response = client.get(f"/api/characters/{character_id}", headers=auth_headers)
    detail_payload = detail_response.get_json()

    assert detail_response.status_code == 200
    assert detail_payload["data"]["appearance_traits"] == "silver hair, blue eyes"

    update_response = client.put(
        f"/api/characters/{character_id}",
        json={"name": "Hero Updated", "appearance_traits": "gold hair"},
        headers=auth_headers,
    )
    update_payload = update_response.get_json()

    assert update_response.status_code == 200
    assert update_payload["data"]["name"] == "Hero Updated"
    assert update_payload["data"]["appearance_traits"] == "gold hair"

    delete_response = client.delete(f"/api/characters/{character_id}", headers=auth_headers)
    delete_payload = delete_response.get_json()

    assert delete_response.status_code == 200
    assert delete_payload["message"] == "Character asset deleted"

    missing_response = client.get(f"/api/characters/{character_id}", headers=auth_headers)
    assert missing_response.status_code == 404


def test_create_character_missing_name_returns_400(client, auth_headers):
    response = client.post("/api/characters", json={}, headers=auth_headers)

    payload = response.get_json()

    assert response.status_code == 400
    assert payload["message"] == "Missing required fields"
    assert "name" in payload["errors"]
