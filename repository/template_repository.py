from sqlalchemy import or_

from infra import db
from models.template import Template


class TemplateRepository:
    def create(self, **kwargs) -> Template:
        template = Template(**kwargs)
        db.session.add(template)
        db.session.commit()
        return template

    def list_all(self) -> list[Template]:
        return Template.query.order_by(Template.id.desc()).all()

    def list_by_ids(self, template_ids: list[int]) -> list[Template]:
        if not template_ids:
            return []
        return Template.query.filter(Template.id.in_(template_ids)).order_by(Template.id.desc()).all()

    def search(self, keyword: str | None = None, template_type: str | None = None) -> list[Template]:
        query = Template.query

        if template_type:
            query = query.filter(Template.type == template_type)

        if keyword:
            like_keyword = f"%{keyword}%"
            query = query.filter(
                or_(
                    Template.name.ilike(like_keyword),
                    Template.tags.ilike(like_keyword),
                    Template.prompt_fragment.ilike(like_keyword),
                )
            )

        return query.order_by(Template.id.desc()).all()
