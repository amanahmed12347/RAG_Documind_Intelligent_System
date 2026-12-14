"""Consistent API error envelopes."""

from datetime import datetime, timezone

from rest_framework import status
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler


class BadRequest(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Bad request."
    default_code = "bad_request"


def _iso_timestamp():
    return datetime.now(timezone.utc).isoformat()


def api_error(code, message):
    return {
        "timestamp": _iso_timestamp(),
        "status": code,
        "message": message,
    }


def _first_validation_message(detail, prefix=""):
    if isinstance(detail, dict):
        for field, value in detail.items():
            label = f"{prefix}{field}" if not prefix else f"{prefix}.{field}"
            return _first_validation_message(value, label)
    if isinstance(detail, (list, tuple)):
        if not detail:
            return "Validation failed."
        return _first_validation_message(detail[0], prefix)
    message = str(detail)
    if prefix:
        return f"{prefix} {message}"
    return message


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is None:
        return Response(
            api_error(status.HTTP_500_INTERNAL_SERVER_ERROR, str(exc)),
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    if isinstance(exc, ValidationError):
        message = _first_validation_message(response.data)
    elif isinstance(exc, (list, tuple)):
        message = str(exc[0]) if exc else "Request failed."
    elif isinstance(response.data, dict) and "detail" in response.data:
        message = str(response.data["detail"])
    else:
        message = str(response.data)

    response.data = api_error(response.status_code, message)
    return response
