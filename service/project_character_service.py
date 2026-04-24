from repository.character_repository import CharacterRepository
from repository.project_character_repository import ProjectCharacterRepository
from repository.project_repository import ProjectRepository


class ProjectCharacterService:
    def __init__(self):
        self.project_repository = ProjectRepository()
        self.character_repository = CharacterRepository()
        self.project_character_repository = ProjectCharacterRepository()

    def add_character_to_project(self, project_id: int, user_id: int, payload: dict):
        project = self.project_repository.get_by_id_and_user_id(project_id, user_id)
        if project is None:
            raise LookupError("Project not found")

        character = self.character_repository.get_by_id_and_user_id(payload["character_id"], user_id)
        if character is None:
            raise LookupError("Character asset not found")

        existing_relation = self.project_character_repository.get_by_project_id_and_character_id(
            project_id,
            character.id,
        )
        if existing_relation is not None:
            raise ValueError("Character already attached to project")

        relation = self.project_character_repository.create(
            project_id=project.id,
            character_id=character.id,
            alias=payload.get("alias"),
        )
        return self.serialize(relation)

    def list_project_characters(self, project_id: int, user_id: int):
        project = self.project_repository.get_by_id_and_user_id(project_id, user_id)
        if project is None:
            raise LookupError("Project not found")

        relations = self.project_character_repository.list_by_project_id(project.id)
        return [self.serialize(relation) for relation in relations]

    def remove_character_from_project(self, project_id: int, relation_id: int, user_id: int):
        project = self.project_repository.get_by_id_and_user_id(project_id, user_id)
        if project is None:
            raise LookupError("Project not found")

        relation = self.project_character_repository.get_by_id_and_project_id(relation_id, project.id)
        if relation is None:
            raise LookupError("Project character relation not found")

        self.project_character_repository.delete(relation)

    @staticmethod
    def serialize(relation):
        return {
            "id": relation.id,
            "project_id": relation.project_id,
            "character_id": relation.character_id,
            "alias": relation.alias,
            "created_at": relation.created_at.isoformat(),
            "character": {
                "id": relation.character.id,
                "user_id": relation.character.user_id,
                "name": relation.character.name,
                "appearance_traits": relation.character.appearance_traits,
                "platform_prompt_map_json": relation.character.platform_prompt_map_json,
                "created_at": relation.character.created_at.isoformat(),
                "updated_at": relation.character.updated_at.isoformat(),
            },
        }
