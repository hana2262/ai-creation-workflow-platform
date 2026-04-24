from repository.character_repository import CharacterRepository
from repository.project_character_repository import ProjectCharacterRepository
from repository.project_repository import ProjectRepository
from repository.template_repository import TemplateRepository
from utils.generation_validator import normalize_provider


class RuleEngineService:
    def __init__(self):
        self.project_repository = ProjectRepository()
        self.character_repository = CharacterRepository()
        self.project_character_repository = ProjectCharacterRepository()
        self.template_repository = TemplateRepository()

    def build_generation_context(self, user_id: int, payload: dict) -> dict:
        project = self.project_repository.get_by_id_and_user_id(payload["project_id"], user_id)
        if project is None:
            raise LookupError("Project not found")

        project_relations = self.project_character_repository.list_by_project_id(project.id)
        project_character_map = {relation.character_id: relation for relation in project_relations}

        selected_character_ids = payload.get("selected_character_ids") or []
        selected_characters = self.character_repository.list_by_ids_and_user_id(selected_character_ids, user_id)
        if selected_character_ids and len(selected_characters) != len(set(selected_character_ids)):
            raise ValueError("Some selected characters are invalid")

        selected_character_map = {character.id: character for character in selected_characters}
        candidate_characters = [relation.character for relation in project_relations]
        for character in selected_characters:
            if character.id not in {item.id for item in candidate_characters}:
                candidate_characters.append(character)

        selected_template_ids = payload.get("selected_template_ids") or []
        selected_templates = self.template_repository.list_by_ids(selected_template_ids)
        if selected_template_ids and len(selected_templates) != len(set(selected_template_ids)):
            raise ValueError("Some selected templates are invalid")

        provider = normalize_provider(payload["provider"])
        filtered_templates = self._filter_templates_for_provider(provider, payload["task_type"])
        allowed_template_map = {template.id: template for template in filtered_templates}
        for template in selected_templates:
            allowed_template_map[template.id] = template

        return {
            "project": project,
            "project_character_relations": project_relations,
            "project_character_map": project_character_map,
            "candidate_characters": candidate_characters,
            "selected_character_map": selected_character_map,
            "allowed_template_map": allowed_template_map,
            "selected_templates": selected_templates,
            "references": payload.get("references") or [],
            "warnings": self._build_selection_warnings(project_character_map, selected_characters),
        }

    def resolve_characters(self, context: dict, extracted: dict) -> tuple[list[dict], list[str]]:
        warnings = list(context["warnings"])
        selected_character_map = context["selected_character_map"]
        project_character_map = context["project_character_map"]

        resolved = []
        seen_ids = set()

        if selected_character_map:
            for character in selected_character_map.values():
                resolved.append(self._serialize_character_asset(character, project_character_map.get(character.id)))
                seen_ids.add(character.id)

        if not selected_character_map:
            mentioned_names = {name.strip().lower() for name in extracted.get("mentioned_character_names", []) if name}
            for relation in context["project_character_relations"]:
                alias = (relation.alias or "").strip().lower()
                name = relation.character.name.strip().lower()
                if name in mentioned_names or (alias and alias in mentioned_names):
                    if relation.character_id not in seen_ids:
                        resolved.append(self._serialize_character_asset(relation.character, relation))
                        seen_ids.add(relation.character_id)

        extracted_ids = [item["id"] for item in resolved]
        if extracted.get("character_count", 0) > 0 and not extracted_ids:
            warnings.append("No allowed character matched the script; prompt will be rendered without injected characters.")

        return resolved, warnings

    def resolve_templates(self, context: dict, extracted: dict) -> list[dict]:
        selected_templates = context["selected_templates"]
        if selected_templates:
            return [self._serialize_template(template) for template in selected_templates]

        candidate_types = self._infer_template_types(extracted)
        theme_tags = {tag.strip().lower() for tag in extracted.get("theme_tags", []) if tag}
        provider = normalize_provider(extracted["provider"])

        results = []
        for template in context["allowed_template_map"].values():
            if candidate_types and template.type not in candidate_types:
                continue
            if theme_tags and not self._template_matches_tags(template, theme_tags):
                continue
            results.append(self._serialize_template(template))

        return results[:5]

    def validate_references(self, references: list) -> list:
        validated = []
        for reference in references:
            if isinstance(reference, str) and reference.strip():
                validated.append(reference.strip())
            elif isinstance(reference, dict) and reference:
                validated.append(reference)
        return validated

    def _filter_templates_for_provider(self, provider: str, task_type: str):
        templates = self.template_repository.list_all()
        results = []
        normalized_task_type = task_type.strip().lower()

        for template in templates:
            if template.platform_scope:
                scopes = {scope.strip().lower().replace("_", "-") for scope in template.platform_scope.split(",") if scope.strip()}
                if provider not in scopes:
                    continue

            if normalized_task_type.startswith("single") and template.type == "group":
                continue

            results.append(template)

        return results

    @staticmethod
    def _build_selection_warnings(project_character_map: dict, selected_characters: list) -> list[str]:
        warnings = []
        for character in selected_characters:
            if character.id not in project_character_map:
                warnings.append(
                    f"Character '{character.name}' is not bound to the project and was included because it was explicitly selected."
                )
        return warnings

    @staticmethod
    def _serialize_character_asset(character, relation=None) -> dict:
        return {
            "id": character.id,
            "name": character.name,
            "alias": relation.alias if relation else None,
            "appearance_traits": character.appearance_traits,
            "platform_prompt_map_json": character.platform_prompt_map_json or {},
        }

    @staticmethod
    def _serialize_template(template) -> dict:
        return {
            "id": template.id,
            "type": template.type,
            "name": template.name,
            "prompt_fragment": template.prompt_fragment,
            "platform_scope": template.platform_scope,
            "tags": template.tags,
        }

    @staticmethod
    def _infer_template_types(extracted: dict) -> set[str]:
        candidate_types = set()
        if extracted.get("actions"):
            candidate_types.add("action")
        if extracted.get("expressions"):
            candidate_types.add("expression")
        if extracted.get("character_count", 0) > 0:
            candidate_types.add("outfit")
        if extracted.get("style_fragments"):
            candidate_types.add("style")
        return candidate_types

    @staticmethod
    def _template_matches_tags(template, theme_tags: set[str]) -> bool:
        haystacks = [
            template.name or "",
            template.tags or "",
            template.prompt_fragment or "",
        ]
        lowered = " ".join(haystacks).lower()
        return any(tag in lowered for tag in theme_tags)
