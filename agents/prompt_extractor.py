import json

from agents.llm_client import LLMClient


class PromptExtractor:
    def __init__(self, llm_client: LLMClient | None = None):
        self.llm_client = llm_client

    def extract(
        self,
        *,
        provider: str,
        task_type: str,
        script_text: str,
        extra_user_input: str | None,
        project_context: dict,
        candidate_characters: list[dict],
        references: list,
    ) -> dict:
        system_prompt = (
            "You extract structured storyboard semantics for image prompt generation. "
            "Return JSON only. Do not invent characters or references not grounded in the input. "
            "Use candidate character names and aliases exactly when matching script mentions."
        )

        user_payload = {
            "provider": provider,
            "task_type": task_type,
            "project_context": project_context,
            "script_text": script_text,
            "extra_user_input": extra_user_input or "",
            "candidate_characters": candidate_characters,
            "references": references,
            "required_output_schema": {
                "scene": "string",
                "actions": ["string"],
                "expressions": ["string"],
                "mentioned_character_names": ["string"],
                "character_count": 0,
                "theme_tags": ["string"],
                "style_fragments": ["string"],
                "negative_fragments": ["string"],
                "constraints": ["string"],
                "warnings": ["string"],
            },
        }

        llm_client = self.llm_client or LLMClient()
        extracted = llm_client.complete_json(system_prompt=system_prompt, user_prompt=json.dumps(user_payload, ensure_ascii=False))
        return {
            "scene": extracted.get("scene") or "",
            "actions": self._normalize_list(extracted.get("actions")),
            "expressions": self._normalize_list(extracted.get("expressions")),
            "mentioned_character_names": self._normalize_list(extracted.get("mentioned_character_names")),
            "character_count": int(extracted.get("character_count") or 0),
            "theme_tags": self._normalize_list(extracted.get("theme_tags")),
            "style_fragments": self._normalize_list(extracted.get("style_fragments")),
            "negative_fragments": self._normalize_list(extracted.get("negative_fragments")),
            "constraints": self._normalize_list(extracted.get("constraints")),
            "warnings": self._normalize_list(extracted.get("warnings")),
        }

    @staticmethod
    def _normalize_list(value) -> list[str]:
        if not isinstance(value, list):
            return []
        results = []
        for item in value:
            if isinstance(item, str):
                normalized = item.strip()
                if normalized:
                    results.append(normalized)
        return results
