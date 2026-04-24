from infra import db
from models.base import TimestampMixin


class CharacterAsset(db.Model, TimestampMixin):
    __tablename__ = "character_assets"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    appearance_traits = db.Column(db.Text, nullable=True)
    platform_prompt_map_json = db.Column(db.JSON, nullable=True)

    user = db.relationship("User", back_populates="character_assets")
    project_characters = db.relationship(
        "ProjectCharacter",
        back_populates="character",
        cascade="all, delete-orphan",
    )
