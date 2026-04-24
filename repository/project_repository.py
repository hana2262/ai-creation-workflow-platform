from infra import db
from models.project import Project


class ProjectRepository:
    def create(self, **kwargs) -> Project:
        project = Project(**kwargs)
        db.session.add(project)
        db.session.commit()
        return project

    def list_by_user_id(self, user_id: int) -> list[Project]:
        return Project.query.filter_by(user_id=user_id).order_by(Project.id.desc()).all()

    def get_by_id_and_user_id(self, project_id: int, user_id: int) -> Project | None:
        return Project.query.filter_by(id=project_id, user_id=user_id).first()

    def update(self, project: Project, **kwargs) -> Project:
        for key, value in kwargs.items():
            setattr(project, key, value)
        db.session.commit()
        return project

    def delete(self, project: Project) -> None:
        db.session.delete(project)
        db.session.commit()
