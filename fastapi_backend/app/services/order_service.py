from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.cart import Cart
from app.models.order import Order, OrderItem, OrderStatus
from app.models.payment import Payment, PaymentStatus
from app.models.product import Product
from app.models.user import User


def build_order_response(order: Order, items: list[dict]) -> dict:
    return {
        "id": order.id,
        "user_id": order.user_id,
        "status": order.status,
        "total_amount": order.total_amount,
        "payment_method": order.payment_method,
        "created_at": order.created_at,
        "items": items,
    }


def get_order_items(db: Session, order_id: str) -> list[dict]:
    rows = (
        db.query(OrderItem, Product)
        .join(Product, Product.id == OrderItem.product_id)
        .filter(OrderItem.order_id == order_id)
        .all()
    )

    items: list[dict] = []

    for order_item, product in rows:
        items.append(
            {
                "id": order_item.id,
                "product_id": order_item.product_id,
                "quantity": order_item.quantity,
                "unit_price": order_item.unit_price,
                "product_name": product.name if product else None,
            }
        )

    return items


def get_order_by_id(db: Session, order_id: str) -> Order | None:
    return (
        db.query(Order)
        .filter(Order.id == order_id)
        .first()
    )


def get_payment_by_order_id(db: Session, order_id: str) -> Payment | None:
    return (
        db.query(Payment)
        .filter(Payment.order_id == order_id)
        .first()
    )


def list_orders(db: Session) -> list[Order]:
    return (
        db.query(Order)
        .order_by(Order.created_at.desc())
        .all()
    )


def list_orders_for_user(db: Session, user_id: str) -> list[Order]:
    return (
        db.query(Order)
        .filter(Order.user_id == user_id)
        .order_by(Order.created_at.desc())
        .all()
    )


def create_order_from_cart(
    db: Session,
    user: User,
    payment_method: str = "cash_on_delivery",
) -> tuple[Order, Payment]:
    cart_items = (
        db.query(Cart)
        .filter(Cart.user_id == user.id)
        .all()
    )

    if not cart_items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cart is empty",
        )

    order_total = Decimal("0.00")
    resolved_items: list[tuple[Cart, Product, Decimal]] = []

    for cart_item in cart_items:
        product = (
            db.query(Product)
            .filter(Product.id == cart_item.product_id)
            .first()
        )

        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found",
            )

        if product.stock < cart_item.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Not enough stock for {product.name}",
            )

        line_total = Decimal(product.price) * cart_item.quantity
        order_total += line_total
        resolved_items.append((cart_item, product, Decimal(product.price)))

    order = Order(
        user_id=user.id,
        status=OrderStatus.PENDING,
        total_amount=order_total,
        payment_method=payment_method,
    )

    db.add(order)
    db.flush()

    for cart_item, product, unit_price in resolved_items:
        db.add(
            OrderItem(
                order_id=order.id,
                product_id=product.id,
                quantity=cart_item.quantity,
                unit_price=unit_price,
            )
        )

        product.stock -= cart_item.quantity
        db.delete(cart_item)

    payment = Payment(
        order_id=order.id,
        amount=order_total,
        provider=payment_method,
        status=PaymentStatus.PENDING,
    )

    db.add(payment)
    db.commit()
    db.refresh(order)
    db.refresh(payment)

    return order, payment


def update_order_status(db: Session, order: Order, status_value: OrderStatus) -> Order:
    order.status = status_value
    db.commit()
    db.refresh(order)
    return order


def confirm_payment(
    db: Session,
    order: Order,
    provider: str = "manual",
    transaction_id: str | None = None,
) -> Payment:
    payment = get_payment_by_order_id(db, order.id)

    if not payment:
        payment = Payment(
            order_id=order.id,
            amount=order.total_amount,
            provider=provider,
            status=PaymentStatus.PENDING,
            transaction_id=transaction_id,
        )
        db.add(payment)
        db.flush()

    payment.provider = provider
    payment.transaction_id = transaction_id or payment.transaction_id
    payment.status = PaymentStatus.PAID

    order.status = OrderStatus.CONFIRMED

    from datetime import datetime, timezone

    payment.paid_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(payment)
    db.refresh(order)

    return payment
