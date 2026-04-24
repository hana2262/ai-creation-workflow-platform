from infra import db
from models.user import User


class UserRepository:
    def create(self, username: str, password_hash: str) -> User:
        user = User(username=username, password_hash=password_hash)
        db.session.add(user)
        db.session.commit()
        return user

    def get_by_username(self, username: str) -> User | None:
        return User.query.filter_by(username=username).first()

    def get_by_id(self, user_id: int) -> User | None:
        return db.session.get(User, user_id)
