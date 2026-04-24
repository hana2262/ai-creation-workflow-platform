def test_template_create_list_and_search(client):
    create_response = client.post(
        "/api/templates",
        json={
            "type": "outfit",
            "name": "School Uniform",
            "gender_scope": "female",
            "prompt_fragment": "clean school uniform",
            "thumbnail_url": "https://example.com/thumb.png",
            "platform_scope": "NovelAI",
            "tags": "school,uniform",
        },
    )
    create_payload = create_response.get_json()

    assert create_response.status_code == 201
    assert create_payload["data"]["name"] == "School Uniform"

    list_response = client.get("/api/templates")
    list_payload = list_response.get_json()

    assert list_response.status_code == 200
    assert len(list_payload["data"]) == 1
    assert list_payload["data"][0]["type"] == "outfit"

    search_response = client.get("/api/templates/search?keyword=uniform&type=outfit")
    search_payload = search_response.get_json()

    assert search_response.status_code == 200
    assert len(search_payload["data"]) == 1
    assert search_payload["data"][0]["name"] == "School Uniform"


def test_template_create_missing_required_fields_returns_400(client):
    response = client.post("/api/templates", json={"name": "Incomplete"})

    payload = response.get_json()

    assert response.status_code == 400
    assert payload["message"] == "Missing required fields"
    assert "type" in payload["errors"]
    assert "prompt_fragment" in payload["errors"]
