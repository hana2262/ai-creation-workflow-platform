from __future__ import annotations

import json
from dataclasses import dataclass
from urllib import error, request

from flask import current_app


class LLMError(Exception):
    """Base LLM client error."""


class LLMConfigurationError(LLMError):
    """Raised when required LLM configuration is missing."""


class LLMRequestError(LLMError):
    """Raised when the upstream LLM request fails."""


@dataclass
class LLMMessage:
    role: str
    content: str


class LLMClient:
    def __init__(self):
        self.provider = current_app.config["LLM_PROVIDER"]
        self.base_url = current_app.config["LLM_API_BASE_URL"].rstrip("/")
        self.api_key = current_app.config["LLM_API_KEY"]
        self.model = current_app.config["LLM_MODEL"]
        self.timeout_seconds = current_app.config["LLM_TIMEOUT_SECONDS"]

    def complete_json(self, system_prompt: str, user_prompt: str) -> dict:
        self._validate_config()

        if self.provider != "openai_compatible":
            raise LLMConfigurationError(f"Unsupported LLM provider: {self.provider}")

        payload = {
            "model": self.model,
            "messages": [
                LLMMessage(role="system", content=system_prompt).__dict__,
                LLMMessage(role="user", content=user_prompt).__dict__,
            ],
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
        }

        response_json = self._post_json(f"{self.base_url}/chat/completions", payload)

        try:
            content = response_json["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as error_detail:
            raise LLMRequestError("LLM response payload is invalid") from error_detail

        try:
            return json.loads(content)
        except json.JSONDecodeError as error_detail:
            raise LLMRequestError("LLM did not return valid JSON") from error_detail

    def _validate_config(self) -> None:
        if not self.api_key:
            raise LLMConfigurationError("LLM_API_KEY is not configured")
        if not self.model:
            raise LLMConfigurationError("LLM_MODEL is not configured")

    def _post_json(self, url: str, payload: dict) -> dict:
        raw_payload = json.dumps(payload).encode("utf-8")
        http_request = request.Request(
            url,
            data=raw_payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )

        try:
            with request.urlopen(http_request, timeout=self.timeout_seconds) as response:
                raw_body = response.read().decode("utf-8")
                return json.loads(raw_body)
        except error.HTTPError as http_error:
            try:
                error_body = http_error.read().decode("utf-8")
            except Exception:
                error_body = str(http_error)
            raise LLMRequestError(f"LLM request failed: {error_body}") from http_error
        except error.URLError as url_error:
            raise LLMRequestError(f"LLM request failed: {url_error.reason}") from url_error
