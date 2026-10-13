from typing import Any

from receipt_service.models import CheckoutPayment, FulfillmentStatus
from receipt_service.receipt_issuer import issue_payment_receipt


def checkout(status: str) -> CheckoutPayment:
    return CheckoutPayment.model_validate(
        {
            "order_id": "ORD-1042",
            "payment_id": "PAY-7391",
            "payment_status": status,
            "customer_name": "Avery Chen",
            "customer_email": "avery@example.com",
            "currency": "USD",
            "items": [{"name": "Canvas weekender", "quantity": 1, "unit_amount": "84.00"}],
        }
    )


class RecordingPdfClient:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []

    def generate_receipt(self, html: str, idempotency_key: str) -> dict[str, Any]:
        self.calls.append((html, idempotency_key))
        return {"document_id": "pdf_1042", "download_url": "https://example.com/receipt.pdf"}


def test_captured_payment_issues_receipt_and_releases_fulfillment() -> None:
    client = RecordingPdfClient()

    result = issue_payment_receipt(checkout("captured"), client)  # type: ignore[arg-type]

    assert result.fulfillment_status is FulfillmentStatus.READY_TO_PACK
    assert result.receipt == {
        "document_id": "pdf_1042",
        "download_url": "https://example.com/receipt.pdf",
    }
    assert client.calls[0][1] == "receipt:ORD-1042:PAY-7391"
    assert "USD 84.00" in client.calls[0][0]


def test_pending_payment_stays_on_hold_without_pdf_call() -> None:
    client = RecordingPdfClient()

    result = issue_payment_receipt(checkout("pending"), client)  # type: ignore[arg-type]

    assert result.fulfillment_status is FulfillmentStatus.ON_HOLD
    assert result.receipt is None
    assert client.calls == []
