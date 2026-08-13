from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.order import OrderStatus
from app.schemas.payment import PaymentResponse


class CheckoutRequest(BaseModel):
    payment_method: str = Field(
        default="cash_on_delivery",
        min_length=2,
        max_length=50,
    )


class OrderStatusUpdate(BaseModel):
    status: OrderStatus


class OrderItemResponse(BaseModel):
    id: str
    product_id: str
    quantity: int
    unit_price: Decimal
    product_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class OrderResponse(BaseModel):
    id: str
    user_id: str
    status: OrderStatus
    total_amount: Decimal
    payment_method: str
    created_at: datetime
    items: List[OrderItemResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class CheckoutResponse(BaseModel):
    message: str
    order: OrderResponse
    payment: PaymentResponse
