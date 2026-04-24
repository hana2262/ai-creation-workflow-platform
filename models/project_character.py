from datetime import datetime, timezone

from infra import db


def utcnow():
    return datetime.now(timezone.utc)


class ProjectCharacter(db.Model):
    __tablename__ = "project_characters"

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=False, index=True)
    character_id = db.Column(db.Integer, db.ForeignKey("character_assets.id"), nullable=False, index=True)
    alias = db.Column(db.String(120), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    project = db.relationship("Project", back_populates="project_characters")
    character = db.relationship("CharacterAsset", back_populates="project_characters")
