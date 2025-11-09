from __future__ import annotations

from enum import Enum
from typing import Any, Dict

try:
    from fastapi import HTTPException, status
except ModuleNotFoundError:  # pragma: no cover
    class HTTPException(Exception):
        def __init__(self, status_code: int, detail: dict | None = None) -> None:
            super().__init__(detail)
            self.status_code = status_code
            self.detail = detail or {}

    class status:  # type: ignore
        HTTP_400_BAD_REQUEST = 400


class ErrorCode(str, Enum):
    GAME_TOS_RESTRICTED = "E_GAME_TOS_RESTRICTED"
    PAYMENT_FAILED = "E_PAYMENT_FAILED"
    ESCROW_STATE = "E_ESCROW_STATE"
    RATE_LIMIT = "E_RATE_LIMIT"
    NOT_FOUND = "E_NOT_FOUND"
    UNAUTHORIZED = "E_UNAUTHORIZED"
    FORBIDDEN = "E_FORBIDDEN"


def error_response(code: ErrorCode, status_code: int, message: str, extra: Dict[str, Any] | None = None) -> HTTPException:
    payload = {"error": code.value, "message": message}
    if extra:
        payload["details"] = extra
    return HTTPException(status_code=status_code, detail=payload)


class BusinessError(Exception):
    def __init__(self, code: ErrorCode, message: str, details: Dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details or {}

    def to_http(self, status_code: int = status.HTTP_400_BAD_REQUEST) -> HTTPException:
        return error_response(self.code, status_code, self.message, self.details)
