"""Basic tests for tuna_sdk types."""

from tuna_sdk.types import (
    Receipt,
    VerifyResult,
    BatchResult,
    BatchItem,
    ParseResult,
    BankInfo,
    HealthStatus,
)


def test_receipt_from_dict():
    data = {
        "bank": "CBETETAA",
        "payer_name": "John",
        "amount": "5000.00",
        "reference": "FT123",
        "status": "success",
        "currency": "ETB",
    }
    r = Receipt.from_dict(data)
    assert r.bank == "CBETETAA"
    assert r.payer_name == "John"
    assert r.amount == "5000.00"
    assert r.reference == "FT123"


def test_receipt_legacy_fields():
    """Support both new and legacy field names."""
    data = {"sender_name": "Ali", "sender_account": "123", "merchant_name": "Shop"}
    r = Receipt.from_dict(data)
    assert r.payer_name == "Ali"
    assert r.payer_account == "123"
    assert r.receiver_name == "Shop"


def test_verify_result_from_dict():
    data = {
        "bank": "CBETETAA",
        "verified": True,
        "duration_ms": 1200,
        "receipt": {"bank": "CBETETAA", "amount": "1000"},
    }
    v = VerifyResult.from_dict(data)
    assert v.verified is True
    assert v.duration_ms == 1200
    assert v.receipt.amount == "1000"


def test_batch_result_from_dict():
    data = {
        "results": [
            {"bank": "CBETETAA", "verified": True},
            {"bank": "telebirr", "verified": False},
        ]
    }
    b = BatchResult.from_dict(data)
    assert b.total == 2
    assert b.verified == 1
    assert b.failed == 1


def test_batch_item_to_dict():
    item = BatchItem(bank="CBETETAA", ref="FT123", extras={"account": "123"})
    d = item.to_dict()
    assert d == {"bank": "CBETETAA", "ref": "FT123", "extras": {"account": "123"}}


def test_batch_item_no_extras():
    item = BatchItem(bank="telebirr", ref="CHQ123")
    d = item.to_dict()
    assert d == {"bank": "telebirr", "ref": "CHQ123"}


def test_parse_result_from_dict():
    data = {"ocr_text": "full text", "qr_content": "https://...", "bank": "CBETETAA"}
    p = ParseResult.from_dict(data)
    assert p.bank == "CBETETAA"
    assert p.qr_content == "https://..."


def test_bank_info_from_dict():
    data = {"id": "CBETETAA", "name": "Commercial Bank of Ethiopia", "type": "bank", "status": "working"}
    b = BankInfo.from_dict(data)
    assert b.id == "CBETETAA"
    assert b.status == "working"


def test_health_from_dict():
    data = {"status": "ok", "banks": ["CBETETAA", "telebirr"]}
    h = HealthStatus.from_dict(data)
    assert h.status == "ok"
    assert len(h.banks) == 2
