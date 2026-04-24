from schemas.prompt_spec_schema import PromptSpec
from utils.generation_validator import normalize_provider


class PromptRenderer:
    TAG_STYLE_PROVIDERS = {"novelai", "stable-diffusion", "sd"}
    NATURAL_LANGUAGE_PROVIDERS = {"gpt-image", "gptimage"}
    TAG_TRANSLATIONS = {
        "教室窗边": "classroom window",
        "清新校园感": "fresh campus atmosphere",
        "校园感": "campus atmosphere",
        "电影感": "cinematic mood",
        "雨夜小巷": "rainy alley at night",
        "教室": "classroom",
        "窗边": "window side",
        "清新": "fresh",
        "校园": "campus",
        "校园氛围": "campus atmosphere",
        "电影氛围": "cinematic mood",
    }
    STYLE_PREFIXES = (
        "希望画面偏",
        "希望画面",
        "希望整体",
        "希望",
        "我想要",
        "我希望",
        "尽量",
        "偏",
        "画面偏",
    )

    def render(self, prompt_spec: PromptSpec) -> tuple[str, list[str]]:
        provider = normalize_provider(prompt_spec.provider)

        if provider in self.TAG_STYLE_PROVIDERS:
            return self._render_tag_style(prompt_spec), []

        if provider in self.NATURAL_LANGUAGE_PROVIDERS:
            return self._render_natural_language(prompt_spec), []

        return self._render_natural_language(prompt_spec), [
            f"Provider '{prompt_spec.provider}' does not have a specialized renderer; fallback renderer was used."
        ]

    def _render_tag_style(self, prompt_spec: PromptSpec) -> str:
        positive_parts = []
        positive_parts.extend(prompt_spec.appearance_fragments)
        positive_parts.extend(prompt_spec.outfit_fragments)
        positive_parts.extend(prompt_spec.expressions)
        positive_parts.extend(prompt_spec.actions)
        positive_parts.extend(self._tagify_scene(prompt_spec.scene))
        positive_parts.extend(self._tagify_style_fragments(prompt_spec.style_fragments))
        positive_parts.extend(prompt_spec.constraints)

        prompt_line = ", ".join(self._dedupe(self._tag_safe(positive_parts)))
        negative_line = ", ".join(self._dedupe(self._tag_safe(prompt_spec.negative_fragments)))

        if negative_line:
            return f"Prompt: {prompt_line}\nNegative: {negative_line}"
        return prompt_line

    def _render_natural_language(self, prompt_spec: PromptSpec) -> str:
        segments = []
        if prompt_spec.used_character_assets:
            character_descriptions = []
            for asset in prompt_spec.used_character_assets:
                fragments = [asset["name"]]
                appearance_details = prompt_spec.appearance_fragments + prompt_spec.outfit_fragments
                if appearance_details:
                    fragments.append(", ".join(self._dedupe(appearance_details)))
                elif asset.get("appearance_traits"):
                    fragments.append(asset["appearance_traits"])
                character_descriptions.append(", ".join(fragments))
            segments.append("Characters: " + "; ".join(character_descriptions) + ".")

        if prompt_spec.scene:
            segments.append(f"Scene: {prompt_spec.scene}.")
        if prompt_spec.actions:
            segments.append("Actions: " + ", ".join(prompt_spec.actions) + ".")
        if prompt_spec.expressions:
            segments.append("Expressions: " + ", ".join(prompt_spec.expressions) + ".")
        if prompt_spec.outfit_fragments:
            segments.append("Outfit details: " + ", ".join(prompt_spec.outfit_fragments) + ".")
        if prompt_spec.style_fragments:
            segments.append("Style: " + ", ".join(prompt_spec.style_fragments) + ".")
        if prompt_spec.constraints:
            segments.append("Constraints: " + ", ".join(prompt_spec.constraints) + ".")
        if prompt_spec.references:
            segments.append(f"References: {len(prompt_spec.references)} explicitly selected reference item(s).")
        if prompt_spec.negative_fragments:
            segments.append("Avoid: " + ", ".join(prompt_spec.negative_fragments) + ".")

        return " ".join(segments).strip()

    @staticmethod
    def _tag_safe(items: list[str]) -> list[str]:
        results = []
        for item in items:
            normalized = item.strip()
            if not normalized:
                continue
            if PromptRenderer._looks_like_human_description(normalized):
                continue
            results.append(normalized)
        return results

    @staticmethod
    def _looks_like_human_description(text: str) -> bool:
        if any("\u4e00" <= char <= "\u9fff" for char in text):
            return True
        return False

    def _tagify_scene(self, scene: str) -> list[str]:
        if not scene or not scene.strip():
            return []
        normalized = self._normalize_tag_phrase(scene)
        if not normalized:
            return []
        return [normalized]

    def _tagify_style_fragments(self, style_fragments: list[str]) -> list[str]:
        results = []
        for fragment in style_fragments:
            normalized = self._normalize_tag_phrase(fragment)
            if normalized:
                results.append(normalized)
        return results

    def _normalize_tag_phrase(self, text: str) -> str:
        cleaned = self._clean_style_text(text)
        if not cleaned:
            return ""
        if not self._looks_like_human_description(cleaned):
            return cleaned.strip().lower()
        if cleaned in self.TAG_TRANSLATIONS:
            return self.TAG_TRANSLATIONS[cleaned]
        for source, target in self.TAG_TRANSLATIONS.items():
            if source in cleaned:
                return target
        return ""

    def _clean_style_text(self, text: str) -> str:
        cleaned = text.strip().strip("。.!?;；，,")
        for prefix in self.STYLE_PREFIXES:
            if cleaned.startswith(prefix):
                cleaned = cleaned[len(prefix) :].strip()
        cleaned = cleaned.strip("。.!?;；，, ")
        return cleaned

    @staticmethod
    def _dedupe(items: list[str]) -> list[str]:
        results = []
        seen = set()
        for item in items:
            normalized = item.strip()
            if not normalized:
                continue
            key = normalized.lower()
            if key in seen:
                continue
            seen.add(key)
            results.append(normalized)
        return results
