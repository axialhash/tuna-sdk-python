"""Tuna SDK — Python client for Ethiopian receipt verification."""

from __future__ import annotations

import httpx
from pathlib import Path
from typing import Any, Optional, Union

from .types import (
    BankInfo,
    BatchItem,
    BatchResult,
    HealthStatus,
    ParseResult,
    VerifyResult,
)

DEFAULT_BASE_URL = "https://api.txna.me"
TIMEOUT = 30.0


class TunaError(Exception):
    """Base error for all Tuna SDK errors."""

    def __init__(self, message: str, bank: Optional[str] = None, status_code: int = 0):
        super().__init__(message)
        self.bank = bank
        self.status_code = status_code


class BankNotSupportedError(TunaError):
    """Raised when the bank is not supported."""

    def __init__(self, message: str, bank: str = "", suggestion: str = ""):
        super().__init__(message, bank=bank, status_code=404)
        self.suggestion = suggestion


class RefError(TunaError):
    """Raised when the reference number is invalid."""

    def __init__(self, message: str, bank: str = ""):
        super().__init__(message, bank=bank, status_code=400)


class EndpointError(TunaError):
    """Raised when the bank endpoint is unreachable."""

    def __init__(self, message: str, bank: str = ""):
        super().__init__(message, bank=bank, status_code=502)


class ExtractionError(TunaError):
    """Raised when receipt data cannot be extracted."""

    def __init__(self, message: str, bank: str = ""):
        super().__init__(message, bank=bank, status_code=422)


_ERROR_MAP: dict[int, type[TunaError]] = {
    400: RefError,
    404: BankNotSupportedError,
    422: ExtractionError,
    502: EndpointError,
}


class Tuna:
    """
    Tuna client for Ethiopian receipt verification.

    Usage:
        from tuna_sdk import Tuna

        tuna = Tuna()
        result = tuna.verify(bank="CBETETAA", ref="FT25211G11JQ", extras={"account": "21827223"})
        print(result.verified, result.receipt.amount)

    Or with auto-detection:
        result = tuna.verify(bank="auto", ref="https://receipt.dashensuperapp.com/receipt/123")
    """

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = TIMEOUT,
        headers: Optional[dict[str, str]] = None,
    ):
        self.base_url = base_url.rstrip("/")
        self._client = httpx.Client(
            timeout=timeout,
            headers=headers or {},
        )

    def close(self) -> None:
        """Close the HTTP client."""
        self._client.close()

    def __enter__(self) -> Tuna:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()

    def _handle_error(self, response: httpx.Response) -> None:
        """Parse error response and raise appropriate exception."""
        try:
            data = response.json()
        except Exception:
            data = {}

        # Backend wraps errors in {"detail": {"error": ..., "message": ..., "bank": ..., "suggestion": ...}}
        detail = data.get("detail", data) if isinstance(data.get("detail"), dict) else data
        message = detail.get("message") or detail.get("error", "Unknown error")
        bank = detail.get("bank", "")
        suggestion = detail.get("suggestion", "")

        error_class = _ERROR_MAP.get(response.status_code, TunaError)
        if error_class is BankNotSupportedError:
            raise BankNotSupportedError(message, bank=bank, suggestion=suggestion)
        raise error_class(message, bank=bank)

    def verify(
        self,
        bank: str,
        ref: str,
        extras: Optional[dict[str, str]] = None,
    ) -> VerifyResult:
        """
        Verify a receipt.

        Args:
            bank: Bank SWIFT code or wallet name (e.g., "CBETETAA", "telebirr").
                  Use "auto" to auto-detect from the reference.
            ref: Receipt reference number, transaction ID, or receipt URL.
            extras: Bank-specific extras (e.g., {"account": "12345678"} for CBE FT refs).

        Returns:
            VerifyResult with verification status and parsed receipt data.

        Raises:
            BankNotSupportedError: Bank not supported (did you mean X?)
            RefError: Invalid reference format
            EndpointError: Bank endpoint unreachable (try again later)
            ExtractionError: Could not extract receipt data
        """
        payload: dict[str, Any] = {"bank": bank, "ref": ref}
        if extras:
            payload["extras"] = extras

        response = self._client.post(f"{self.base_url}/verify", json=payload)
        if response.status_code != 200:
            self._handle_error(response)
        return VerifyResult.from_dict(response.json())

    def verify_batch(self, items: list[BatchItem]) -> BatchResult:
        """
        Verify multiple receipts in a single request.

        Args:
            items: List of BatchItem objects, each with bank, ref, and optional extras.

        Returns:
            BatchResult with per-item results and summary counts.

        Raises:
            TunaError: If the batch request fails entirely.
        """
        processed = []
        for item in items:
            if isinstance(item, dict):
                processed.append(item)
            else:
                processed.append(item.to_dict())
        payload = {"items": processed}
        response = self._client.post(f"{self.base_url}/verify/batch", json=payload)
        if response.status_code != 200:
            self._handle_error(response)
        return BatchResult.from_dict(response.json())

    def parse_image(self, file: Union[str, Path, bytes]) -> ParseResult:
        """
        Parse a receipt image (OCR + QR detection).

        Args:
            file: Image file path, bytes, or file-like object.

        Returns:
            ParseResult with OCR text, QR content, detected bank/ref/amount.
        """
        if isinstance(file, (str, Path)):
            path = Path(file)
            files = {"file": (path.name, path.read_bytes())}
        elif isinstance(file, bytes):
            files = {"file": ("image.png", file)}
        else:
            files = {"file": ("image.png", file.read())}

        response = self._client.post(f"{self.base_url}/parse-image", files=files)
        if response.status_code != 200:
            self._handle_error(response)
        return ParseResult.from_dict(response.json())

    def info(self) -> list[BankInfo]:
        """
        List all supported banks with metadata.

        Returns:
            List of BankInfo objects.
        """
        response = self._client.get(f"{self.base_url}/info")
        if response.status_code != 200:
            self._handle_error(response)
        data = response.json()
        return [BankInfo.from_dict(b) for b in data.get("banks", data if isinstance(data, list) else [])]

    def health(self) -> HealthStatus:
        """
        Check API health and supported bank IDs.

        Returns:
            HealthStatus with overall status and bank list.
        """
        response = self._client.get(f"{self.base_url}/health")
        if response.status_code != 200:
            self._handle_error(response)
        return HealthStatus.from_dict(response.json())


# Async version
class AsyncTuna:
    """
    Async Tuna client for Ethiopian receipt verification.

    Usage:
        from tuna_sdk import AsyncTuna

        async with AsyncTuna() as tuna:
            result = await tuna.verify(bank="CBETETAA", ref="FT25211G11JQ")
            print(result.verified)
    """

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = TIMEOUT,
        headers: Optional[dict[str, str]] = None,
    ):
        self.base_url = base_url.rstrip("/")
        self._client = httpx.AsyncClient(
            timeout=timeout,
            headers=headers or {},
        )

    async def close(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> AsyncTuna:
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()

    def _handle_error(self, response: httpx.Response) -> None:
        try:
            data = response.json()
        except Exception:
            data = {}
        message = data.get("error") or data.get("detail", {}).get("error", "Unknown error")
        bank = data.get("bank", "")
        suggestion = ""
        if response.status_code == 404 and "did you mean" in message.lower():
            idx = message.lower().find("did you mean")
            if idx >= 0:
                suggestion = message[idx:]
        error_class = _ERROR_MAP.get(response.status_code, TunaError)
        if error_class is BankNotSupportedError:
            raise BankNotSupportedError(message, bank=bank, suggestion=suggestion)
        raise error_class(message, bank=bank)

    async def verify(
        self, bank: str, ref: str, extras: Optional[dict[str, str]] = None
    ) -> VerifyResult:
        payload: dict[str, Any] = {"bank": bank, "ref": ref}
        if extras:
            payload["extras"] = extras
        response = await self._client.post(f"{self.base_url}/verify", json=payload)
        if response.status_code != 200:
            self._handle_error(response)
        return VerifyResult.from_dict(response.json())

    async def verify_batch(self, items: list[BatchItem]) -> BatchResult:
        processed = []
        for item in items:
            if isinstance(item, dict):
                processed.append(item)
            else:
                processed.append(item.to_dict())
        payload = {"items": processed}
        response = await self._client.post(f"{self.base_url}/verify/batch", json=payload)
        if response.status_code != 200:
            self._handle_error(response)
        return BatchResult.from_dict(response.json())

    async def parse_image(self, file: Union[str, Path, bytes]) -> ParseResult:
        if isinstance(file, (str, Path)):
            path = Path(file)
            files = {"file": (path.name, path.read_bytes())}
        elif isinstance(file, bytes):
            files = {"file": ("image.png", file)}
        else:
            files = {"file": ("image.png", file.read())}
        response = await self._client.post(f"{self.base_url}/parse-image", files=files)
        if response.status_code != 200:
            self._handle_error(response)
        return ParseResult.from_dict(response.json())

    async def info(self) -> list[BankInfo]:
        response = await self._client.get(f"{self.base_url}/info")
        if response.status_code != 200:
            self._handle_error(response)
        data = response.json()
        return [BankInfo.from_dict(b) for b in data.get("banks", data if isinstance(data, list) else [])]

    async def health(self) -> HealthStatus:
        response = await self._client.get(f"{self.base_url}/health")
        if response.status_code != 200:
            self._handle_error(response)
        return HealthStatus.from_dict(response.json())
