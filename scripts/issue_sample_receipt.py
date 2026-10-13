import json

from receipt_service.infrai_pdf import InfraiPdfClient
from receipt_service.models import CheckoutPayment
from receipt_service.receipt_issuer import issue_payment_receipt


def main() -> None:
    checkout = CheckoutPayment.model_validate(
        {
            "order_id": "ORD-1042",
            "payment_id": "PAY-7391",
            "payment_status": "captured",
            "customer_name": "Avery Chen",
            "customer_email": "avery@example.com",
            "currency": "USD",
            "items": [
                {"name": "Canvas weekender", "quantity": 1, "unit_amount": "84.00"},
                {"name": "Luggage tag", "quantity": 2, "unit_amount": "9.50"},
            ],
        }
    )
    client = InfraiPdfClient()
    try:
        result = issue_payment_receipt(checkout, client)
        print(json.dumps(result.model_dump(mode="json"), indent=2))
    finally:
        client.close()


if __name__ == "__main__":
    main()
