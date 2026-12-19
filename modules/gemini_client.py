"""Thin wrapper around the official google-genai SDK with errors, timeout and retries."""
import time
from typing import TypeVar

from google import genai
from google.genai import errors, types
from pydantic import BaseModel, ValidationError

from config import Settings

T = TypeVar("T", bound=BaseModel)

TRANSIENT_CODES = {408, 429, 500, 502, 503, 504}


class GeminiError(Exception):
    """Base class. The message is safe to show to the user (it never holds the key)."""


class MissingAPIKeyError(GeminiError):
    pass


class InvalidAPIKeyError(GeminiError):
    pass


class QuotaExceededError(GeminiError):
    pass


class ModelUnavailableError(GeminiError):
    pass


class APITimeoutError(GeminiError):
    pass


class ServiceError(GeminiError):
    pass


class BadResponseError(GeminiError):
    pass


def _is_timeout(exc: Exception) -> bool:
    # Matched by name so it works whichever HTTP library the SDK version uses.
    return isinstance(exc, TimeoutError) or "Timeout" in type(exc).__name__


def _is_connection_error(exc: Exception) -> bool:
    name = type(exc).__name__
    return isinstance(exc, ConnectionError) or "Connect" in name or "Network" in name \
        or "Protocol" in name


class GeminiClient:
    def __init__(self, settings: Settings, client=None, sleep=time.sleep):
        """`client` and `sleep` can be replaced by fakes in tests."""
        if client is None:
            if not settings.api_key:
                raise MissingAPIKeyError(
                    "No Gemini API key found. Copy .env.example to .env, add your key "
                    "after GEMINI_API_KEY= and try again.")
            client = genai.Client(
                api_key=settings.api_key,
                # The SDK expects the timeout in milliseconds.
                http_options=types.HttpOptions(timeout=settings.timeout_seconds * 1000),
            )
        self._client = client
        self._sleep = sleep
        self.model = settings.model
        self.max_retries = settings.max_retries

    def generate_json(self, system_instruction: str, prompt: str, schema: type[T]) -> T:
        """Call Gemini and return the reply validated against `schema`."""
        generation_config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            response_json_schema=schema.model_json_schema(),
        )
        for attempt in range(self.max_retries + 1):
            try:
                response = self._client.models.generate_content(
                    model=self.model, contents=prompt, config=generation_config)
                return self._parse(response, schema)
            except BadResponseError:
                # A malformed reply is often fixed by simply asking once more.
                if attempt >= min(1, self.max_retries):
                    raise
            except errors.APIError as exc:
                if exc.code not in TRANSIENT_CODES or attempt >= self.max_retries:
                    raise self._translate(exc) from exc
            except Exception as exc:
                if not (_is_timeout(exc) or _is_connection_error(exc)):
                    raise ServiceError(
                        f"Unexpected error while calling Gemini ({type(exc).__name__}).") from exc
                if attempt >= self.max_retries:
                    if _is_timeout(exc):
                        raise APITimeoutError(
                            "Gemini took too long to reply. Try fewer questions, or increase "
                            "GEMINI_TIMEOUT_SECONDS in .env.") from exc
                    raise ServiceError(
                        "Could not connect to Gemini. Check your internet connection.") from exc
            self._sleep(2 ** attempt)  # exponential backoff: 1s, 2s, 4s...
        raise ServiceError("Gemini request failed.")  # not normally reached

    @staticmethod
    def _parse(response, schema: type[T]) -> T:
        text = (getattr(response, "text", None) or "").strip()
        if not text:
            raise BadResponseError(
                "Gemini returned an empty reply (it may have been blocked by safety "
                "filters). Change your input and try again.")
        if text.startswith("```"):
            text = text.strip("`").strip()
            text = text.removeprefix("json").strip()
        try:
            return schema.model_validate_json(text)
        except ValidationError as exc:
            raise BadResponseError(
                "Gemini's reply was not in the expected format. Please try again.") from exc

    def _translate(self, exc: errors.APIError) -> GeminiError:
        """Turn an HTTP error into a clear message."""
        code = exc.code
        detail = f"{exc.status} {exc.message}".lower()
        if code == 401 or "api key not valid" in detail or "api_key_invalid" in detail \
                or "api key expired" in detail:
            return InvalidAPIKeyError(
                "Your Gemini API key was rejected. Check GEMINI_API_KEY in .env "
                "(create a key in Google AI Studio).")
        if code == 403:
            return InvalidAPIKeyError(
                "Permission denied. Check that your API key is active and is allowed "
                f"to use the model '{self.model}'.")
        if code == 429:
            return QuotaExceededError(
                "Gemini quota or rate limit reached. Wait a minute and retry. If it "
                "continues, check your usage limits in Google AI Studio.")
        if code == 404:
            return ModelUnavailableError(
                f"The model '{self.model}' is not available. Set GEMINI_MODEL in .env "
                "to a model listed in Google AI Studio.")
        if code in (408, 504):
            return APITimeoutError("Gemini took too long to reply. Please try again.")
        if code >= 500:
            return ServiceError("Gemini is temporarily unavailable. Please try again shortly.")
        return ServiceError(f"Gemini rejected the request (error {code} {exc.status}).")
