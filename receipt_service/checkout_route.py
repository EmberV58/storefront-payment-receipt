from collections.abc import Iterator

from fastapi import Depends, FastAPI, HTTPException

from .infrai_pdf import InfraiError, InfraiPdfClient
from .models import CheckoutPayment, ReceiptResult
from .receipt_issuer import issue_payment_receipt

service = FastAPI(title="Storefront receipt service")


def pdf_client() -> Iterator[InfraiPdfClient]:
    client = InfraiPdfClient()
    try:
        yield client
    finally:
        client.close()


@service.post("/orders/payment-receipt", response_model=ReceiptResult)
def payment_receipt(
    checkout: CheckoutPayment,
    client: InfraiPdfClient = Depends(pdf_client),
) -> ReceiptResult:
    try:
        return issue_payment_receipt(checkout, client)
    except InfraiError as exc:
        client_status = exc.status_code if 400 <= exc.status_code < 500 else 502
        raise HTTPException(
            status_code=client_status,
            detail={"code": exc.code, "error": exc.details},
        ) from exc
