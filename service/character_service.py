from repository.character_repository import CharacterRepository


class CharacterService:
    def __init__(self):
        self.character_repository = CharacterRepository()

    def create_character(self, user_id: int, payload: dict):
        character = self.character_repository.create(
            user_id=user_id,
            name=payload["name"].strip(),
            appearance_traits=payload.get("appearance_traits"),
            platform_prompt_map_json=payload.get("platform_prompt_map_json"),
        )
        return self.serialize(character)

    def list_characters(self, user_id: int):
        return [self.serialize(character) for character in self.character_repository.list_by_user_id(user_id)]

    def get_character(self, character_id: int, user_id: int):
        character = self.character_repository.get_by_id_and_user_id(character_id, user_id)
        if character is None:
            raise LookupError("Character asset not found")
        return self.serialize(character)

    def update_character(self, character_id: int, user_id: int, payload: dict):
        character = self.character_repository.get_by_id_and_user_id(character_id, user_id)
        if character is None:
            raise LookupError("Character asset not found")

        update_data = {
            "name": payload.get("name", character.name),
            "appearance_traits": payload.get("appearance_traits", character.appearance_traits),
            "platform_prompt_map_json": payload.get(
                "platform_prompt_map_json",
                character.platform_prompt_map_json,
            ),
        }
        character = self.character_repository.update(character, **update_data)
        return self.serialize(character)

    def delete_character(self, character_id: int, user_id: int):
        character = self.character_repository.get_by_id_and_user_id(character_id, user_id)
        if character is None:
            raise LookupError("Character asset not found")
        self.character_repository.delete(character)

    @staticmethod
    def serialize(character):
        return {
            "id": character.id,
            "user_id": character.user_id,
            "name": character.name,
            "appearance_traits": character.appearance_traits,
            "platform_prompt_map_json": character.platform_prompt_map_json,
            "created_at": character.created_at.isoformat(),
            "updated_at": character.updated_at.isoformat(),
        }
