from decimal import Decimal
from html import escape

from .infrai_pdf import InfraiPdfClient
from .models import (
    CheckoutPayment,
    CustomerUpdate,
    FulfillmentStatus,
    PaymentStatus,
    ReceiptResult,
)


def _money(amount: Decimal, currency: str) -> str:
    return f"{currency.upper()} {amount:.2f}"


def render_receipt(checkout: CheckoutPayment) -> str:
    rows = []
    total = Decimal("0")
    for item in checkout.items:
        line_total = item.unit_amount * item.quantity
        total += line_total
        rows.append(
            "<tr>"
            f"<td>{escape(item.name)}</td><td>{item.quantity}</td>"
            f"<td>{_money(line_total, checkout.currency)}</td>"
            "</tr>"
        )
    return (
        "<!doctype html><html><body>"
        f"<h1>Payment receipt</h1><p>Order {escape(checkout.order_id)}</p>"
        f"<p>Customer: {escape(checkout.customer_name)}</p>"
        "<table><thead><tr><th>Item</th><th>Qty</th><th>Total</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table>"
        f"<strong>Paid: {_money(total, checkout.currency)}</strong>"
        f"<p>Payment reference: {escape(checkout.payment_id)}</p>"
        "</body></html>"
    )


def issue_payment_receipt(
    checkout: CheckoutPayment, pdf_client: InfraiPdfClient
) -> ReceiptResult:
    if checkout.payment_status is not PaymentStatus.CAPTURED:
        return ReceiptResult(
            order_id=checkout.order_id,
            payment_status=checkout.payment_status,
            fulfillment_status=FulfillmentStatus.ON_HOLD,
            receipt=None,
            customer_update=CustomerUpdate(
                channel="email",
                recipient=checkout.customer_email,
                message=f"Order {checkout.order_id} is waiting for payment capture.",
            ),
        )

    receipt = pdf_client.generate_receipt(
        render_receipt(checkout),
        idempotency_key=f"receipt:{checkout.order_id}:{checkout.payment_id}",
    )
    return ReceiptResult(
        order_id=checkout.order_id,
        payment_status=checkout.payment_status,
        fulfillment_status=FulfillmentStatus.READY_TO_PACK,
        receipt=receipt,
        customer_update=CustomerUpdate(
            channel="email",
            recipient=checkout.customer_email,
            message=f"Payment received for order {checkout.order_id}; your receipt is ready.",
        ),
    )
