from flask import Blueprint, g, request

from service.character_service import CharacterService
from utils.response import error_response, success_response
from utils.security import auth_required
from utils.validator import require_fields

character_bp = Blueprint("characters", __name__)

character_service = CharacterService()


@character_bp.post("")
@auth_required
def create_character():
    payload = request.get_json(silent=True) or {}
    missing_fields = require_fields(payload, ["name"])
    if missing_fields:
        return error_response("Missing required fields", status_code=400, errors=missing_fields)

    result = character_service.create_character(g.current_user.id, payload)
    return success_response(result, message="Character asset created", status_code=201)


@character_bp.get("")
@auth_required
def list_characters():
    result = character_service.list_characters(g.current_user.id)
    return success_response(result)


@character_bp.get("/<int:character_id>")
@auth_required
def get_character(character_id: int):
    try:
        result = character_service.get_character(character_id, g.current_user.id)
    except LookupError as error:
        return error_response(str(error), status_code=404)
    return success_response(result)


@character_bp.put("/<int:character_id>")
@auth_required
def update_character(character_id: int):
    payload = request.get_json(silent=True) or {}
    try:
        result = character_service.update_character(character_id, g.current_user.id, payload)
    except LookupError as error:
        return error_response(str(error), status_code=404)
    return success_response(result, message="Character asset updated")


@character_bp.delete("/<int:character_id>")
@auth_required
def delete_character(character_id: int):
    try:
        character_service.delete_character(character_id, g.current_user.id)
    except LookupError as error:
        return error_response(str(error), status_code=404)
    return success_response(message="Character asset deleted")
