from flask import current_app


def get_setting(key: str, default=None):
    return current_app.config.get(key, default)
