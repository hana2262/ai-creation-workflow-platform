from flask import Blueprint, request

from service.auth_service import AuthService
from utils.response import error_response, success_response
from utils.validator import require_fields

auth_bp = Blueprint("auth", __name__)

auth_service = AuthService()


@auth_bp.post("/register")
def register():
    payload = request.get_json(silent=True) or {}
    missing_fields = require_fields(payload, ["username", "password"])
    if missing_fields:
        return error_response("Missing required fields", status_code=400, errors=missing_fields)

    try:
        result = auth_service.register(payload["username"], payload["password"])
    except ValueError as error:
        return error_response(str(error), status_code=400)

    return success_response(result, message="User registered", status_code=201)


@auth_bp.post("/login")
def login():
    payload = request.get_json(silent=True) or {}
    missing_fields = require_fields(payload, ["username", "password"])
    if missing_fields:
        return error_response("Missing required fields", status_code=400, errors=missing_fields)

    try:
        result = auth_service.login(payload["username"], payload["password"])
    except ValueError as error:
        return error_response(str(error), status_code=401)

    return success_response(result, message="Login successful")
