from agents.llm_client import LLMRequestError


def test_generation_prompt_success_returns_prompt_spec(
    client,
    auth_headers,
    create_project,
    create_character,
    create_template,
    attach_character_to_project,
    monkeypatch,
):
    project = create_project(target_platform="novelai")
    character = create_character(name="Ariel")
    attach_character_to_project(project["id"], character["id"], alias="Captain")
    template = create_template(
        type="action",
        name="Running Motion",
        prompt_fragment="dynamic running pose",
        platform_scope="novelai",
        tags="run,action",
    )

    monkeypatch.setattr(
        "api.generation_api.prompt_generation_service.prompt_extractor.extract",
        lambda **_kwargs: {
            "scene": "rainy night street",
            "actions": ["running"],
            "expressions": ["focused"],
            "mentioned_character_names": ["Captain"],
            "character_count": 1,
            "theme_tags": ["run"],
            "style_fragments": ["cinematic"],
            "negative_fragments": ["extra limbs"],
            "constraints": ["single subject"],
            "warnings": [],
        },
    )

    response = client.post(
        "/api/generation/prompt",
        json={
            "project_id": project["id"],
            "provider": "novelai",
            "task_type": "single_character_illustration",
            "script_text": "Captain runs through a rainy alley.",
            "selected_template_ids": [template["id"]],
            "references": [{"type": "image", "url": "https://example.com/ref-1.png"}],
        },
        headers=auth_headers,
    )

    payload = response.get_json()
    prompt_spec = payload["data"]["prompt_spec"]
    final_prompt = payload["data"]["final_prompt"]

    assert response.status_code == 200
    assert payload["success"] is True
    assert "final_prompt" in payload["data"]
    assert prompt_spec["provider"] == "novelai"
    assert prompt_spec["scene"] == "rainy night street"
    assert prompt_spec["character_ids"] == [character["id"]]
    assert prompt_spec["used_templates"][0]["id"] == template["id"]
    assert payload["data"]["used_assets"]["references"][0]["url"] == "https://example.com/ref-1.png"
    assert "silver hair" in prompt_spec["appearance_fragments"]
    assert "blue eyes" in prompt_spec["appearance_fragments"]
    assert "dynamic running pose" in prompt_spec["actions"]
    assert "single subject" in prompt_spec["constraints"]
    assert "cinematic" in prompt_spec["style_fragments"]
    assert "focused" in prompt_spec["expressions"]
    assert "银发" not in final_prompt


def test_generation_prompt_novelai_prefers_provider_specific_tags_and_separates_slots(
    client,
    auth_headers,
    create_project,
    create_character,
    create_template,
    attach_character_to_project,
    monkeypatch,
):
    project = create_project(target_platform="novelai")
    character = create_character(
        name="女主角A",
        appearance_traits="黑长直，红色眼睛，白衬衫，百褶裙",
        platform_prompt_map_json={
            "novelai": "1girl, black long hair, red eyes, white shirt, pleated skirt"
        },
    )
    attach_character_to_project(project["id"], character["id"])
    template = create_template(
        type="expression",
        name="Shy Face",
        prompt_fragment="shy smile, blush",
        platform_scope="novelai",
        tags="shy,blush",
    )

    monkeypatch.setattr(
        "api.generation_api.prompt_generation_service.prompt_extractor.extract",
        lambda **_kwargs: {
            "scene": "classroom window",
            "actions": ["looking back"],
            "expressions": [],
            "mentioned_character_names": ["女主角A"],
            "character_count": 1,
            "theme_tags": ["campus"],
            "style_fragments": ["fresh campus style"],
            "negative_fragments": ["extra characters"],
            "constraints": ["single character", "full body", "no extra characters"],
            "warnings": [],
        },
    )

    response = client.post(
        "/api/generation/prompt",
        json={
            "project_id": project["id"],
            "provider": "novelai",
            "task_type": "single_character_illustration",
            "script_text": "女主一个人在教室窗边，害羞地回头看，穿白衬衫。",
            "selected_character_ids": [character["id"]],
            "selected_template_ids": [template["id"]],
        },
        headers=auth_headers,
    )

    payload = response.get_json()
    prompt_spec = payload["data"]["prompt_spec"]
    final_prompt = payload["data"]["final_prompt"]

    assert response.status_code == 200
    assert "black long hair" in prompt_spec["appearance_fragments"]
    assert "red eyes" in prompt_spec["appearance_fragments"]
    assert "white shirt" in prompt_spec["outfit_fragments"]
    assert "pleated skirt" in prompt_spec["outfit_fragments"]
    assert "shy smile" in prompt_spec["expressions"]
    assert "blush" in prompt_spec["expressions"]
    assert "fresh campus style" in prompt_spec["style_fragments"]
    assert "single character" in prompt_spec["constraints"]
    assert "shy smile" not in prompt_spec["constraints"]
    assert "fresh campus style" not in prompt_spec["constraints"]
    assert "黑长直" not in final_prompt
    assert "白衬衫" not in final_prompt
    assert "black long hair" in final_prompt
    assert "white shirt" in final_prompt


def test_generation_prompt_novelai_tag_renderer_keeps_scene_and_style_via_english_tags(
    client,
    auth_headers,
    create_project,
    create_character,
    create_template,
    attach_character_to_project,
    monkeypatch,
):
    project = create_project(target_platform="novelai")
    character = create_character(
        name="Heroine",
        appearance_traits="黑长直，红色眼睛，白衬衫，百褶裙",
        platform_prompt_map_json={
            "novelai": "1girl, black long hair, red eyes, white shirt, pleated skirt"
        },
    )
    attach_character_to_project(project["id"], character["id"])
    template = create_template(
        type="expression",
        name="Shy Face",
        prompt_fragment="shy smile, blush",
        platform_scope="novelai",
        tags="shy,blush",
    )

    monkeypatch.setattr(
        "api.generation_api.prompt_generation_service.prompt_extractor.extract",
        lambda **_kwargs: {
            "scene": "教室窗边",
            "actions": ["looking back"],
            "expressions": [],
            "mentioned_character_names": ["Heroine"],
            "character_count": 1,
            "theme_tags": ["campus"],
            "style_fragments": ["清新校园感", "希望画面偏清新校园感。", "cinematic lighting"],
            "negative_fragments": [],
            "constraints": ["single character"],
            "warnings": [],
        },
    )

    response = client.post(
        "/api/generation/prompt",
        json={
            "project_id": project["id"],
            "provider": "novelai",
            "task_type": "single_character_illustration",
            "script_text": "女主一个人在教室窗边，害羞地回头看，穿白衬衫。",
            "selected_character_ids": [character["id"]],
            "selected_template_ids": [template["id"]],
        },
        headers=auth_headers,
    )

    payload = response.get_json()
    final_prompt = payload["data"]["final_prompt"]

    assert response.status_code == 200
    assert "classroom window" in final_prompt
    assert "fresh campus atmosphere" in final_prompt
    assert "cinematic lighting" in final_prompt
    assert "教室窗边" not in final_prompt
    assert "清新校园感" not in final_prompt
    assert "希望画面偏清新校园感。" not in final_prompt
    assert "black long hair" in final_prompt
    assert "white shirt" in final_prompt
    assert "黑长直" not in final_prompt


def test_generation_prompt_gpt_image_can_use_human_readable_appearance_traits(
    client,
    auth_headers,
    create_project,
    create_character,
    attach_character_to_project,
    monkeypatch,
):
    project = create_project(target_platform="gpt-image")
    character = create_character(
        name="女主角A",
        appearance_traits="黑长直，红色眼睛，白衬衫，百褶裙",
        platform_prompt_map_json={
            "novelai": "1girl, black long hair, red eyes, white shirt, pleated skirt"
        },
    )
    attach_character_to_project(project["id"], character["id"])

    monkeypatch.setattr(
        "api.generation_api.prompt_generation_service.prompt_extractor.extract",
        lambda **_kwargs: {
            "scene": "classroom window",
            "actions": ["looking back"],
            "expressions": ["shy"],
            "mentioned_character_names": ["女主角A"],
            "character_count": 1,
            "theme_tags": [],
            "style_fragments": ["fresh campus style"],
            "negative_fragments": [],
            "constraints": ["single character"],
            "warnings": [],
        },
    )

    response = client.post(
        "/api/generation/prompt",
        json={
            "project_id": project["id"],
            "provider": "gpt-image",
            "task_type": "single_character_illustration",
            "script_text": "女主一个人在教室窗边，害羞地回头看，穿白衬衫。",
            "selected_character_ids": [character["id"]],
        },
        headers=auth_headers,
    )

    payload = response.get_json()
    final_prompt = payload["data"]["final_prompt"]

    assert response.status_code == 200
    assert "黑长直" in final_prompt
    assert "白衬衫" in final_prompt
    assert "black long hair" not in final_prompt


def test_generation_prompt_missing_fields_returns_400(client, auth_headers):
    response = client.post(
        "/api/generation/prompt",
        json={"provider": "novelai"},
        headers=auth_headers,
    )

    payload = response.get_json()

    assert response.status_code == 400
    assert payload["message"] == "Missing or invalid fields"
    assert "project_id" in payload["errors"]
    assert "task_type" in payload["errors"]


def test_generation_prompt_llm_failure_returns_502(
    client,
    auth_headers,
    create_project,
    monkeypatch,
):
    project = create_project()

    def _raise_error(**_kwargs):
        raise LLMRequestError("LLM request failed: timeout")

    monkeypatch.setattr(
        "api.generation_api.prompt_generation_service.prompt_extractor.extract",
        _raise_error,
    )

    response = client.post(
        "/api/generation/prompt",
        json={
            "project_id": project["id"],
            "provider": "novelai",
            "task_type": "single_character_illustration",
            "script_text": "A lone girl stands in silence.",
        },
        headers=auth_headers,
    )

    payload = response.get_json()

    assert response.status_code == 502
    assert payload["message"] == "LLM request failed: timeout"
