from flask import Blueprint, g, request

from service.project_character_service import ProjectCharacterService
from service.project_service import ProjectService
from utils.response import error_response, success_response
from utils.security import auth_required
from utils.validator import require_fields

project_bp = Blueprint("projects", __name__)

project_service = ProjectService()
project_character_service = ProjectCharacterService()


@project_bp.post("")
@auth_required
def create_project():
    payload = request.get_json(silent=True) or {}
    missing_fields = require_fields(payload, ["name"])
    if missing_fields:
        return error_response("Missing required fields", status_code=400, errors=missing_fields)

    result = project_service.create_project(g.current_user.id, payload)
    return success_response(result, message="Project created", status_code=201)


@project_bp.get("")
@auth_required
def list_projects():
    result = project_service.list_projects(g.current_user.id)
    return success_response(result)


@project_bp.get("/<int:project_id>")
@auth_required
def get_project(project_id: int):
    try:
        result = project_service.get_project(project_id, g.current_user.id)
    except LookupError as error:
        return error_response(str(error), status_code=404)
    return success_response(result)


@project_bp.put("/<int:project_id>")
@auth_required
def update_project(project_id: int):
    payload = request.get_json(silent=True) or {}
    try:
        result = project_service.update_project(project_id, g.current_user.id, payload)
    except LookupError as error:
        return error_response(str(error), status_code=404)
    return success_response(result, message="Project updated")


@project_bp.delete("/<int:project_id>")
@auth_required
def delete_project(project_id: int):
    try:
        project_service.delete_project(project_id, g.current_user.id)
    except LookupError as error:
        return error_response(str(error), status_code=404)
    return success_response(message="Project deleted")


@project_bp.post("/<int:project_id>/characters")
@auth_required
def add_project_character(project_id: int):
    payload = request.get_json(silent=True) or {}
    missing_fields = require_fields(payload, ["character_id"])
    if missing_fields:
        return error_response("Missing required fields", status_code=400, errors=missing_fields)

    try:
        result = project_character_service.add_character_to_project(project_id, g.current_user.id, payload)
    except LookupError as error:
        return error_response(str(error), status_code=404)
    except ValueError as error:
        return error_response(str(error), status_code=400)

    return success_response(result, message="Character attached to project", status_code=201)


@project_bp.get("/<int:project_id>/characters")
@auth_required
def list_project_characters(project_id: int):
    try:
        result = project_character_service.list_project_characters(project_id, g.current_user.id)
    except LookupError as error:
        return error_response(str(error), status_code=404)
    return success_response(result)


@project_bp.delete("/<int:project_id>/characters/<int:relation_id>")
@auth_required
def delete_project_character(project_id: int, relation_id: int):
    try:
        project_character_service.remove_character_from_project(project_id, relation_id, g.current_user.id)
    except LookupError as error:
        return error_response(str(error), status_code=404)
    return success_response(message="Project character relation deleted")
