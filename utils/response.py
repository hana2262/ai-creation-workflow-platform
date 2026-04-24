from flask import jsonify


def success_response(data=None, message="success", status_code=200):
    return jsonify({"success": True, "message": message, "data": data}), status_code


def error_response(message="error", status_code=400, errors=None):
    payload = {"success": False, "message": message, "data": None}
    if errors is not None:
        payload["errors"] = errors
    return jsonify(payload), status_code
