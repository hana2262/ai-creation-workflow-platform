SUPPORTED_PROVIDERS = {
    "novelai",
    "stable-diffusion",
    "stable_diffusion",
    "sd",
    "gpt-image",
    "gpt_image",
    "gptimage",
}


def validate_generation_request(payload: dict) -> list[str]:
    errors = []

    required_fields = ["project_id", "provider", "task_type", "script_text"]
    for field in required_fields:
        value = payload.get(field)
        if value is None:
            errors.append(field)
            continue
        if isinstance(value, str) and not value.strip():
            errors.append(field)

    references = payload.get("references")
    if references is not None and not isinstance(references, list):
        errors.append("references")

    for list_field in ("selected_character_ids", "selected_template_ids"):
        value = payload.get(list_field)
        if value is not None and not isinstance(value, list):
            errors.append(list_field)

    return errors


def normalize_provider(provider: str) -> str:
    return provider.strip().lower().replace("_", "-")


def is_supported_provider(provider: str) -> bool:
    return normalize_provider(provider) in SUPPORTED_PROVIDERS
