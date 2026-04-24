from flask import Blueprint, request

from service.template_service import TemplateService
from utils.response import error_response, success_response
from utils.validator import require_fields

template_bp = Blueprint("templates", __name__)

template_service = TemplateService()


@template_bp.get("")
def list_templates():
    result = template_service.list_templates()
    return success_response(result)


@template_bp.post("")
def create_template():
    payload = request.get_json(silent=True) or {}
    missing_fields = require_fields(payload, ["type", "name", "prompt_fragment"])
    if missing_fields:
        return error_response("Missing required fields", status_code=400, errors=missing_fields)

    result = template_service.create_template(payload)
    return success_response(result, message="Template created", status_code=201)


@template_bp.get("/search")
def search_templates():
    keyword = request.args.get("keyword")
    template_type = request.args.get("type")
    result = template_service.search_templates(keyword=keyword, template_type=template_type)
    return success_response(result)
