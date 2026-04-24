import os

import pytest


pytestmark = pytest.mark.skipif(
    (
        not os.getenv("RUN_REAL_LLM_TESTS", "").lower() == "true"
        or not os.getenv("LLM_API_KEY")
        or not os.getenv("LLM_MODEL")
    ),
    reason="Real LLM integration requires RUN_REAL_LLM_TESTS=true plus LLM_API_KEY and LLM_MODEL",
)


def test_generation_prompt_with_real_llm(
    app,
    client,
    auth_headers,
    create_project,
    create_character,
    attach_character_to_project,
):
    project = create_project(target_platform="gpt-image")
    character = create_character(
        name="Mina",
        appearance_traits="short silver hair, amber eyes, black coat",
        platform_prompt_map_json={"gpt-image": "short silver hair, amber eyes, black coat"},
    )
    attach_character_to_project(project["id"], character["id"])

    app.config.update(
        {
            "LLM_PROVIDER": os.getenv("LLM_PROVIDER", "openai_compatible"),
            "LLM_API_BASE_URL": os.getenv("LLM_API_BASE_URL", "https://api.openai.com/v1"),
            "LLM_API_KEY": os.getenv("LLM_API_KEY"),
            "LLM_MODEL": os.getenv("LLM_MODEL"),
            "LLM_TIMEOUT_SECONDS": int(os.getenv("LLM_TIMEOUT_SECONDS", "30")),
        }
    )

    response = client.post(
        "/api/generation/prompt",
        json={
            "project_id": project["id"],
            "provider": "gpt-image",
            "task_type": "single_character_illustration",
            "script_text": "Mina turns toward the neon street, holding her coat collar with a calm expression.",
        },
        headers=auth_headers,
    )

    payload = response.get_json()

    assert response.status_code == 200
    assert payload["data"]["prompt_spec"]["scene"]
    assert payload["data"]["prompt_spec"]["character_ids"] == [character["id"]]
    assert payload["data"]["final_prompt"]
