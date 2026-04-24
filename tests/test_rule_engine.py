from service.rule_engine_service import RuleEngineService


def test_rule_engine_allows_explicit_selected_character_outside_project(
    app,
    registered_user,
    create_project,
    create_character,
):
    project = create_project()
    outsider = create_character(name="Outsider")

    with app.app_context():
        service = RuleEngineService()
        context = service.build_generation_context(
            registered_user["id"],
            {
                "project_id": project["id"],
                "provider": "novelai",
                "task_type": "single_character_illustration",
                "script_text": "Outsider stands in the rain.",
                "selected_character_ids": [outsider["id"]],
                "selected_template_ids": [],
                "references": [],
            },
        )
        resolved, warnings = service.resolve_characters(
            context,
            {
                "mentioned_character_names": [],
                "character_count": 1,
                "provider": "novelai",
            },
        )

    assert len(resolved) == 1
    assert resolved[0]["id"] == outsider["id"]
    assert any("not bound to the project" in warning for warning in warnings)


def test_rule_engine_matches_project_character_by_script_name(
    app,
    registered_user,
    create_project,
    create_character,
    attach_character_to_project,
):
    project = create_project()
    hero = create_character(name="Ariel")
    attach_character_to_project(project["id"], hero["id"], alias="Captain")

    with app.app_context():
        service = RuleEngineService()
        context = service.build_generation_context(
            registered_user["id"],
            {
                "project_id": project["id"],
                "provider": "novelai",
                "task_type": "single_character_illustration",
                "script_text": "Captain looks back at the city lights.",
                "selected_character_ids": [],
                "selected_template_ids": [],
                "references": [],
            },
        )
        resolved, warnings = service.resolve_characters(
            context,
            {
                "mentioned_character_names": ["Captain"],
                "character_count": 1,
                "provider": "novelai",
            },
        )

    assert warnings == []
    assert len(resolved) == 1
    assert resolved[0]["name"] == "Ariel"


def test_rule_engine_filters_templates_by_provider_and_semantics(
    app,
    registered_user,
    create_project,
    create_template,
):
    project = create_project()
    create_template(
        type="action",
        name="Running Motion",
        prompt_fragment="dynamic running pose",
        platform_scope="novelai",
        tags="run,fast,action",
    )
    create_template(
        type="style",
        name="Oil Painting",
        prompt_fragment="oil painting texture",
        platform_scope="gpt-image",
        tags="oil painting",
    )

    with app.app_context():
        service = RuleEngineService()
        context = service.build_generation_context(
            registered_user["id"],
            {
                "project_id": project["id"],
                "provider": "novelai",
                "task_type": "single_character_illustration",
                "script_text": "A girl runs forward.",
                "selected_character_ids": [],
                "selected_template_ids": [],
                "references": [],
            },
        )
        templates = service.resolve_templates(
            context,
            {
                "actions": ["running"],
                "expressions": [],
                "style_fragments": [],
                "character_count": 1,
                "theme_tags": ["run"],
                "provider": "novelai",
            },
        )

    assert len(templates) == 1
    assert templates[0]["name"] == "Running Motion"
