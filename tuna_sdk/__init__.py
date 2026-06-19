"""Tuna SDK — Python client for Ethiopian receipt verification."""

from .client import (
    Tuna,
    AsyncTuna,
    TunaError,
    BankNotSupportedError,
    RefError,
    EndpointError,
    ExtractionError,
)
from .types import (
    Receipt,
    VerifyResult,
    BatchResult,
    BatchItem,
    ParseResult,
    BankInfo,
    HealthStatus,
)

__all__ = [
    "Tuna",
    "AsyncTuna",
    "TunaError",
    "BankNotSupportedError",
    "RefError",
    "EndpointError",
    "ExtractionError",
    "Receipt",
    "VerifyResult",
    "BatchResult",
    "BatchItem",
    "ParseResult",
    "BankInfo",
    "HealthStatus",
]
__version__ = "0.1.0"
