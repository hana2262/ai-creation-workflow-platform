from typing import Iterable


def require_fields(payload: dict, fields: Iterable[str]) -> list[str]:
    missing_fields = []

    for field in fields:
        value = payload.get(field)
        if value is None:
            missing_fields.append(field)
            continue
        if isinstance(value, str) and not value.strip():
            missing_fields.append(field)

    return missing_fields
