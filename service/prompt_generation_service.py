from agents.llm_client import LLMConfigurationError, LLMRequestError
from agents.prompt_composer import PromptComposer
from agents.prompt_extractor import PromptExtractor
from agents.prompt_renderer import PromptRenderer
from schemas.prompt_spec_schema import PromptSpec
from service.rule_engine_service import RuleEngineService
from utils.generation_validator import is_supported_provider, normalize_provider


class PromptGenerationService:
    def __init__(
        self,
        *,
        rule_engine_service: RuleEngineService | None = None,
        prompt_extractor: PromptExtractor | None = None,
        prompt_composer: PromptComposer | None = None,
        prompt_renderer: PromptRenderer | None = None,
    ):
        self.rule_engine_service = rule_engine_service or RuleEngineService()
        self.prompt_extractor = prompt_extractor or PromptExtractor()
        self.prompt_composer = prompt_composer or PromptComposer()
        self.prompt_renderer = prompt_renderer or PromptRenderer()

    def generate_prompt(self, user_id: int, payload: dict) -> dict:
        provider = normalize_provider(payload["provider"])
        if not is_supported_provider(provider):
            raise ValueError("Unsupported provider")

        context = self.rule_engine_service.build_generation_context(user_id, payload)
        extracted = self.prompt_extractor.extract(
            provider=provider,
            task_type=payload["task_type"],
            script_text=payload["script_text"],
            extra_user_input=payload.get("extra_user_input"),
            project_context={
                "project_name": context["project"].name,
                "description": context["project"].description,
                "target_platform": context["project"].target_platform,
                "content_type": context["project"].content_type,
                "status": context["project"].status,
            },
            candidate_characters=[
                {
                    "id": character.id,
                    "name": character.name,
                    "aliases": [
                        relation.alias
                        for relation in context["project_character_relations"]
                        if relation.character_id == character.id and relation.alias
                    ],
                    "appearance_traits": character.appearance_traits,
                }
                for character in context["candidate_characters"]
            ],
            references=context["references"],
        )
        extracted["provider"] = provider

        used_character_assets, warnings = self.rule_engine_service.resolve_characters(context, extracted)
        used_templates = self.rule_engine_service.resolve_templates(context, extracted)
        references = self.rule_engine_service.validate_references(context["references"])

        prompt_spec = self.prompt_composer.compose(
            provider=provider,
            task_type=payload["task_type"],
            extracted=extracted,
            used_character_assets=used_character_assets,
            used_templates=used_templates,
            references=references,
            extra_user_input=payload.get("extra_user_input"),
        )

        final_prompt, render_warnings = self.prompt_renderer.render(prompt_spec)
        prompt_spec.final_prompt = final_prompt
        prompt_spec.warnings.extend(warnings)
        prompt_spec.warnings.extend(render_warnings)

        return {
            "prompt_spec": prompt_spec.to_dict(),
            "final_prompt": final_prompt,
            "used_assets": {
                "characters": used_character_assets,
                "templates": used_templates,
                "references": references,
            },
            "warnings": prompt_spec.warnings,
        }


__all__ = ["PromptGenerationService", "LLMConfigurationError", "LLMRequestError", "PromptSpec"]
