"""Tuna SDK types — typed dataclasses for all API responses."""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass(frozen=True)
class Receipt:
    """Parsed receipt data from a bank endpoint."""

    bank: str
    payer_name: Optional[str] = None
    payer_account: Optional[str] = None
    receiver_name: Optional[str] = None
    receiver_account: Optional[str] = None
    amount: Optional[str] = None
    currency: str = "ETB"
    reference: Optional[str] = None
    status: Optional[str] = None
    paid_at: Optional[str] = None
    source_url: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Receipt:
        return cls(
            bank=data.get("bank", ""),
            payer_name=data.get("payer_name") or data.get("sender_name"),
            payer_account=data.get("payer_account") or data.get("sender_account"),
            receiver_name=data.get("receiver_name") or data.get("merchant_name"),
            receiver_account=data.get("receiver_account"),
            amount=data.get("amount"),
            currency=data.get("currency", "ETB"),
            reference=data.get("reference") or data.get("ref"),
            status=data.get("status"),
            paid_at=data.get("paid_at") or data.get("date") or data.get("timestamp"),
            source_url=data.get("source_url"),
        )


@dataclass(frozen=True)
class VerifyResult:
    """Result of a receipt verification."""

    bank: str
    verified: bool
    duration_ms: int = 0
    receipt: Optional[Receipt] = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> VerifyResult:
        receipt_data = data.get("receipt")
        return cls(
            bank=data.get("bank", ""),
            verified=data.get("verified", False),
            duration_ms=data.get("duration_ms", 0),
            receipt=Receipt.from_dict(receipt_data) if receipt_data else None,
        )


@dataclass(frozen=True)
class BatchResult:
    """Result of a batch verification."""

    total: int
    verified: int
    failed: int
    results: list[VerifyResult] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> BatchResult:
        results = [VerifyResult.from_dict(r) for r in data.get("results", [])]
        return cls(
            total=len(results),
            verified=sum(1 for r in results if r.verified),
            failed=sum(1 for r in results if not r.verified),
            results=results,
        )


@dataclass(frozen=True)
class ParseResult:
    """Result of an image/QR parse operation."""

    ocr_text: Optional[str] = None
    qr_content: Optional[str] = None
    bank: Optional[str] = None
    ref: Optional[str] = None
    amount: Optional[str] = None
    account: Optional[str] = None
    extras: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ParseResult:
        return cls(
            ocr_text=data.get("ocr_text"),
            qr_content=data.get("qr_content"),
            bank=data.get("bank"),
            ref=data.get("ref"),
            amount=data.get("amount"),
            account=data.get("account"),
            extras=data.get("extras", {}),
        )


@dataclass(frozen=True)
class BankInfo:
    """Bank metadata from the manifest."""

    id: str
    name: str
    type: str
    status: str  # working, partial, stub
    requires: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> BankInfo:
        return cls(
            id=data.get("id", ""),
            name=data.get("name", ""),
            type=data.get("type", ""),
            status=data.get("status", "unknown"),
            requires=data.get("requires", []),
        )


@dataclass(frozen=True)
class HealthStatus:
    """Health check result."""

    status: str
    banks: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> HealthStatus:
        return cls(
            status=data.get("status", "unknown"),
            banks=data.get("banks", []),
        )


@dataclass(frozen=True)
class BatchItem:
    """A single item in a batch verification request."""

    bank: str
    ref: str
    extras: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {"bank": self.bank, "ref": self.ref}
        if self.extras:
            d["extras"] = self.extras
        return d
