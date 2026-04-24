from repository.project_repository import ProjectRepository


class ProjectService:
    def __init__(self):
        self.project_repository = ProjectRepository()

    def create_project(self, user_id: int, payload: dict):
        project = self.project_repository.create(
            user_id=user_id,
            name=payload["name"].strip(),
            description=payload.get("description"),
            target_platform=payload.get("target_platform"),
            content_type=payload.get("content_type"),
            status=payload.get("status") or "draft",
        )
        return self.serialize(project)

    def list_projects(self, user_id: int):
        return [self.serialize(project) for project in self.project_repository.list_by_user_id(user_id)]

    def get_project(self, project_id: int, user_id: int):
        project = self.project_repository.get_by_id_and_user_id(project_id, user_id)
        if project is None:
            raise LookupError("Project not found")
        return self.serialize(project)

    def update_project(self, project_id: int, user_id: int, payload: dict):
        project = self.project_repository.get_by_id_and_user_id(project_id, user_id)
        if project is None:
            raise LookupError("Project not found")

        update_data = {
            "name": payload.get("name", project.name),
            "description": payload.get("description", project.description),
            "target_platform": payload.get("target_platform", project.target_platform),
            "content_type": payload.get("content_type", project.content_type),
            "status": payload.get("status", project.status),
        }
        project = self.project_repository.update(project, **update_data)
        return self.serialize(project)

    def delete_project(self, project_id: int, user_id: int):
        project = self.project_repository.get_by_id_and_user_id(project_id, user_id)
        if project is None:
            raise LookupError("Project not found")
        self.project_repository.delete(project)

    @staticmethod
    def serialize(project):
        return {
            "id": project.id,
            "user_id": project.user_id,
            "name": project.name,
            "description": project.description,
            "target_platform": project.target_platform,
            "content_type": project.content_type,
            "status": project.status,
            "created_at": project.created_at.isoformat(),
            "updated_at": project.updated_at.isoformat(),
        }
