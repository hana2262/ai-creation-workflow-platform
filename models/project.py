from infra import db
from models.base import TimestampMixin


class Project(db.Model, TimestampMixin):
    __tablename__ = "projects"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)
    target_platform = db.Column(db.String(50), nullable=True)
    content_type = db.Column(db.String(50), nullable=True)
    status = db.Column(db.String(30), nullable=False, default="draft")

    user = db.relationship("User", back_populates="projects")
    project_characters = db.relationship(
        "ProjectCharacter",
        back_populates="project",
        cascade="all, delete-orphan",
    )
