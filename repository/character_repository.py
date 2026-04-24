from infra import db
from models.character_asset import CharacterAsset


class CharacterRepository:
    def create(self, **kwargs) -> CharacterAsset:
        character = CharacterAsset(**kwargs)
        db.session.add(character)
        db.session.commit()
        return character

    def list_by_user_id(self, user_id: int) -> list[CharacterAsset]:
        return CharacterAsset.query.filter_by(user_id=user_id).order_by(CharacterAsset.id.desc()).all()

    def list_by_ids_and_user_id(self, character_ids: list[int], user_id: int) -> list[CharacterAsset]:
        if not character_ids:
            return []
        return (
            CharacterAsset.query.filter(
                CharacterAsset.user_id == user_id,
                CharacterAsset.id.in_(character_ids),
            )
            .order_by(CharacterAsset.id.desc())
            .all()
        )

    def get_by_id_and_user_id(self, character_id: int, user_id: int) -> CharacterAsset | None:
        return CharacterAsset.query.filter_by(id=character_id, user_id=user_id).first()

    def update(self, character: CharacterAsset, **kwargs) -> CharacterAsset:
        for key, value in kwargs.items():
            setattr(character, key, value)
        db.session.commit()
        return character

    def delete(self, character: CharacterAsset) -> None:
        db.session.delete(character)
        db.session.commit()
