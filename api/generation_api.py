from flask import Blueprint, g, request

from agents.llm_client import LLMConfigurationError, LLMRequestError
from service.prompt_generation_service import PromptGenerationService
from utils.generation_validator import validate_generation_request
from utils.response import error_response, success_response
from utils.security import auth_required

generation_bp = Blueprint("generation", __name__)

prompt_generation_service = PromptGenerationService()


@generation_bp.post("/prompt")
@auth_required
def generate_prompt():
    payload = request.get_json(silent=True) or {}
    errors = validate_generation_request(payload)
    if errors:
        return error_response("Missing or invalid fields", status_code=400, errors=errors)

    try:
        result = prompt_generation_service.generate_prompt(g.current_user.id, payload)
    except ValueError as error:
        return error_response(str(error), status_code=400)
    except LookupError as error:
        return error_response(str(error), status_code=404)
    except LLMConfigurationError as error:
        return error_response(str(error), status_code=500)
    except LLMRequestError as error:
        return error_response(str(error), status_code=502)

    return success_response(result, message="Prompt generated")
