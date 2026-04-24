from schemas.prompt_spec_schema import PromptSpec
from utils.generation_validator import normalize_provider


class PromptComposer:
    TAG_STYLE_PROVIDERS = {"novelai", "stable-diffusion", "sd"}
    OUTFIT_KEYWORDS = {
        "shirt",
        "skirt",
        "dress",
        "jacket",
        "coat",
        "uniform",
        "blouse",
        "hoodie",
        "pants",
        "shorts",
        "kimono",
        "armor",
        "衬衫",
        "裙",
        "外套",
        "校服",
        "百褶",
        "裙子",
        "连衣裙",
        "上衣",
        "裤",
        "斗篷",
    }
    EXPRESSION_KEYWORDS = {
        "smile",
        "blush",
        "shy",
        "happy",
        "sad",
        "angry",
        "focused",
        "calm",
        "crying",
        "grin",
        "wink",
        "expression",
        "微笑",
        "害羞",
        "脸红",
        "表情",
        "平静",
        "难过",
        "生气",
    }
    STYLE_KEYWORDS = {
        "cinematic",
        "lighting",
        "style",
        "aesthetic",
        "mood",
        "atmosphere",
        "campus",
        "anime",
        "film",
        "fresh",
        "dramatic",
        "清新",
        "氛围",
        "风格",
        "校园",
        "光影",
        "电影感",
    }
    CONSTRAINT_KEYWORDS = {
        "single",
        "solo",
        "full body",
        "upper body",
        "close-up",
        "must",
        "only",
        "no ",
        "reference",
        "character",
        "单人",
        "全身",
        "半身",
        "特写",
        "必须",
        "禁止",
        "不要",
        "参考",
    }

    def compose(
        self,
        *,
        provider: str,
        task_type: str,
        extracted: dict,
        used_character_assets: list[dict],
        used_templates: list[dict],
        references: list,
        extra_user_input: str | None,
    ) -> PromptSpec:
        provider = normalize_provider(provider)
        appearance_fragments = []
        outfit_fragments = []
        style_fragments = list(extracted.get("style_fragments", []))
        negative_fragments = list(extracted.get("negative_fragments", []))
        constraints = list(extracted.get("constraints", []))
        expressions = list(extracted.get("expressions", []))
        actions = list(extracted.get("actions", []))
        warnings = list(extracted.get("warnings", []))

        for asset in used_character_assets:
            provider_map = asset.get("platform_prompt_map_json") or {}
            provider_fragment = provider_map.get(provider) or provider_map.get(provider.replace("-", "_"))
            character_source = self._resolve_character_source(provider, provider_fragment, asset.get("appearance_traits"))
            for fragment in self._split_fragments(character_source):
                slot = self._classify_fragment(fragment)
                if slot == "outfit":
                    outfit_fragments.append(fragment)
                elif slot == "style":
                    style_fragments.append(fragment)
                elif slot == "expression":
                    expressions.append(fragment)
                else:
                    appearance_fragments.append(fragment)

        for template in used_templates:
            fragments = self._split_fragments(template.get("prompt_fragment"))
            if template["type"] == "outfit":
                outfit_fragments.extend(fragments)
            elif template["type"] == "expression":
                expressions.extend(fragments)
            elif template["type"] == "action":
                actions.extend(fragments)
            elif template["type"] == "style":
                style_fragments.extend(fragments)
            elif template["type"] == "negative":
                negative_fragments.extend(fragments)
            else:
                for fragment in fragments:
                    slot = self._classify_fragment(fragment)
                    if slot == "expression":
                        expressions.append(fragment)
                    elif slot == "style":
                        style_fragments.append(fragment)
                    elif slot == "outfit":
                        outfit_fragments.append(fragment)
                    elif slot == "constraint":
                        constraints.append(fragment)

        if extra_user_input:
            for fragment in self._split_fragments(extra_user_input):
                slot = self._classify_fragment(fragment)
                if slot == "constraint":
                    constraints.append(fragment)
                elif slot == "style":
                    style_fragments.append(fragment)
                elif slot == "expression":
                    expressions.append(fragment)
                elif slot == "outfit":
                    outfit_fragments.append(fragment)
                else:
                    style_fragments.append(fragment)

        return PromptSpec(
            provider=provider,
            task_type=task_type,
            character_ids=[asset["id"] for asset in used_character_assets],
            character_count=max(extracted.get("character_count", 0), len(used_character_assets)),
            scene=extracted.get("scene", ""),
            actions=self._dedupe(actions),
            expressions=self._dedupe(expressions),
            appearance_fragments=self._dedupe(appearance_fragments),
            outfit_fragments=self._dedupe(outfit_fragments),
            style_fragments=self._dedupe(style_fragments),
            negative_fragments=self._dedupe(negative_fragments),
            references=references,
            constraints=self._dedupe(constraints),
            used_character_assets=used_character_assets,
            used_templates=used_templates,
            provider_options={},
            warnings=warnings,
        )

    def _resolve_character_source(self, provider: str, provider_fragment: str | None, appearance_traits: str | None) -> str | None:
        if provider in self.TAG_STYLE_PROVIDERS and provider_fragment:
            return provider_fragment
        if provider in self.TAG_STYLE_PROVIDERS:
            return appearance_traits
        return appearance_traits or provider_fragment

    def _classify_fragment(self, fragment: str) -> str:
        lowered = fragment.strip().lower()
        if not lowered:
            return "appearance"
        if any(keyword in lowered for keyword in self.OUTFIT_KEYWORDS):
            return "outfit"
        if any(keyword in lowered for keyword in self.EXPRESSION_KEYWORDS):
            return "expression"
        if any(keyword in lowered for keyword in self.STYLE_KEYWORDS):
            return "style"
        if any(keyword in lowered for keyword in self.CONSTRAINT_KEYWORDS):
            return "constraint"
        return "appearance"

    @staticmethod
    def _split_fragments(text) -> list[str]:
        if not isinstance(text, str) or not text.strip():
            return []
        normalized = text.replace("\n", ",")
        return [item.strip() for item in normalized.split(",") if item.strip()]

    @staticmethod
    def _dedupe(items: list[str]) -> list[str]:
        results = []
        seen = set()
        for item in items:
            key = item.lower()
            if key in seen:
                continue
            seen.add(key)
            results.append(item)
        return results
