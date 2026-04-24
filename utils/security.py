from functools import wraps

from flask import current_app, g, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from werkzeug.security import check_password_hash, generate_password_hash

from repository.user_repository import UserRepository
from utils.response import error_response


def hash_password(password: str) -> str:
    return generate_password_hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return check_password_hash(password_hash, password)


def generate_access_token(user_id: int) -> str:
    serializer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    return serializer.dumps({"user_id": user_id})


def decode_access_token(token: str):
    serializer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    return serializer.loads(token, max_age=current_app.config["AUTH_TOKEN_EXPIRES_IN"])


def auth_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        authorization = request.headers.get("Authorization", "")
        prefix = "Bearer "
        if not authorization.startswith(prefix):
            return error_response("Authorization header is required", status_code=401)

        token = authorization[len(prefix) :]

        try:
            payload = decode_access_token(token)
        except SignatureExpired:
            return error_response("Access token expired", status_code=401)
        except BadSignature:
            return error_response("Invalid access token", status_code=401)

        user = UserRepository().get_by_id(payload["user_id"])
        if user is None:
            return error_response("User not found", status_code=401)

        g.current_user = user
        return view_func(*args, **kwargs)

    return wrapper
