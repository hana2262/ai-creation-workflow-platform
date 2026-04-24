from datetime import datetime, timezone

from infra import db


def utcnow():
    return datetime.now(timezone.utc)


class Template(db.Model):
    __tablename__ = "templates"

    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(50), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False, index=True)
    gender_scope = db.Column(db.String(30), nullable=True)
    prompt_fragment = db.Column(db.Text, nullable=False)
    thumbnail_url = db.Column(db.String(255), nullable=True)
    platform_scope = db.Column(db.String(100), nullable=True)
    tags = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
