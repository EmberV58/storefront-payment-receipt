from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, Field


class PaymentStatus(str, Enum):
    PENDING = "pending"
    CAPTURED = "captured"


class FulfillmentStatus(str, Enum):
    ON_HOLD = "on_hold"
    READY_TO_PACK = "ready_to_pack"


class LineItem(BaseModel):
    name: str
    quantity: int = Field(gt=0)
    unit_amount: Decimal = Field(ge=0)


class CheckoutPayment(BaseModel):
    order_id: str
    payment_id: str
    payment_status: PaymentStatus
    customer_name: str
    customer_email: str
    currency: str = Field(min_length=3, max_length=3)
    items: list[LineItem] = Field(min_length=1)


class CustomerUpdate(BaseModel):
    channel: str
    recipient: str
    message: str


class ReceiptResult(BaseModel):
    order_id: str
    payment_status: PaymentStatus
    fulfillment_status: FulfillmentStatus
    receipt: dict[str, object] | None
    customer_update: CustomerUpdate
