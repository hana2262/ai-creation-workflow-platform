from infra import db
from models.project_character import ProjectCharacter


class ProjectCharacterRepository:
    def create(self, **kwargs) -> ProjectCharacter:
        relation = ProjectCharacter(**kwargs)
        db.session.add(relation)
        db.session.commit()
        return relation

    def list_by_project_id(self, project_id: int) -> list[ProjectCharacter]:
        return (
            ProjectCharacter.query.filter_by(project_id=project_id)
            .order_by(ProjectCharacter.id.desc())
            .all()
        )

    def get_by_project_id_and_character_id(self, project_id: int, character_id: int) -> ProjectCharacter | None:
        return ProjectCharacter.query.filter_by(project_id=project_id, character_id=character_id).first()

    def get_by_id_and_project_id(self, relation_id: int, project_id: int) -> ProjectCharacter | None:
        return ProjectCharacter.query.filter_by(id=relation_id, project_id=project_id).first()

    def delete(self, relation: ProjectCharacter) -> None:
        db.session.delete(relation)
        db.session.commit()
