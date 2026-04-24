from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class PromptSpec:
    provider: str
    task_type: str
    character_ids: list[int] = field(default_factory=list)
    character_count: int = 0
    scene: str = ""
    actions: list[str] = field(default_factory=list)
    expressions: list[str] = field(default_factory=list)
    appearance_fragments: list[str] = field(default_factory=list)
    outfit_fragments: list[str] = field(default_factory=list)
    style_fragments: list[str] = field(default_factory=list)
    negative_fragments: list[str] = field(default_factory=list)
    references: list[dict[str, Any] | str] = field(default_factory=list)
    constraints: list[str] = field(default_factory=list)
    used_character_assets: list[dict[str, Any]] = field(default_factory=list)
    used_templates: list[dict[str, Any]] = field(default_factory=list)
    provider_options: dict[str, Any] = field(default_factory=dict)
    final_prompt: str = ""
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
