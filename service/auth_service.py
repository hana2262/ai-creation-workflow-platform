from repository.user_repository import UserRepository
from utils.security import generate_access_token, hash_password, verify_password


class AuthService:
    def __init__(self):
        self.user_repository = UserRepository()

    def register(self, username: str, password: str):
        existing_user = self.user_repository.get_by_username(username)
        if existing_user is not None:
            raise ValueError("Username already exists")

        user = self.user_repository.create(
            username=username.strip(),
            password_hash=hash_password(password),
        )
        return self._build_auth_payload(user)

    def login(self, username: str, password: str):
        user = self.user_repository.get_by_username(username.strip())
        if user is None or not verify_password(password, user.password_hash):
            raise ValueError("Invalid username or password")

        return self._build_auth_payload(user)

    def _build_auth_payload(self, user):
        return {
            "access_token": generate_access_token(user.id),
            "user": {
                "id": user.id,
                "username": user.username,
                "created_at": user.created_at.isoformat(),
                "updated_at": user.updated_at.isoformat(),
            },
        }
