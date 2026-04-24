from infra import db
from models.base import TimestampMixin


class User(db.Model, TimestampMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)

    projects = db.relationship("Project", back_populates="user", cascade="all, delete-orphan")
    character_assets = db.relationship(
        "CharacterAsset",
        back_populates="user",
        cascade="all, delete-orphan",
    )
