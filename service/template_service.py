from repository.template_repository import TemplateRepository


class TemplateService:
    def __init__(self):
        self.template_repository = TemplateRepository()

    def create_template(self, payload: dict):
        template = self.template_repository.create(
            type=payload["type"].strip(),
            name=payload["name"].strip(),
            gender_scope=payload.get("gender_scope"),
            prompt_fragment=payload["prompt_fragment"].strip(),
            thumbnail_url=payload.get("thumbnail_url"),
            platform_scope=payload.get("platform_scope"),
            tags=payload.get("tags"),
        )
        return self.serialize(template)

    def list_templates(self):
        return [self.serialize(template) for template in self.template_repository.list_all()]

    def search_templates(self, keyword: str | None = None, template_type: str | None = None):
        templates = self.template_repository.search(keyword=keyword, template_type=template_type)
        return [self.serialize(template) for template in templates]

    @staticmethod
    def serialize(template):
        return {
            "id": template.id,
            "type": template.type,
            "name": template.name,
            "gender_scope": template.gender_scope,
            "prompt_fragment": template.prompt_fragment,
            "thumbnail_url": template.thumbnail_url,
            "platform_scope": template.platform_scope,
            "tags": template.tags,
            "created_at": template.created_at.isoformat(),
        }
