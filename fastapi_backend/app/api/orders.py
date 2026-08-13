from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, require_roles
from app.db.database import get_db
from app.models.order import OrderStatus
from app.models.user import User, UserRole
from app.schemas.order import (
    CheckoutRequest,
    CheckoutResponse,
    OrderResponse,
    OrderStatusUpdate,
)
from app.schemas.payment import PaymentResponse
from app.services.order_service import (
    build_order_response,
    create_order_from_cart,
    get_order_by_id,
    get_order_items,
    list_orders,
    list_orders_for_user,
    update_order_status,
)


router = APIRouter(
    prefix="/orders",
    tags=["Orders"],
)


@router.post(
    "/checkout",
    response_model=CheckoutResponse,
    status_code=status.HTTP_201_CREATED,
)
def checkout(
    request: CheckoutRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.CUSTOMER)),
):
    order, payment = create_order_from_cart(
        db,
        current_user,
        payment_method=request.payment_method,
    )

    return {
        "message": "Order created successfully",
        "order": build_order_response(
            order,
            get_order_items(db, order.id),
        ),
        "payment": payment,
    }


@router.get("", response_model=list[OrderResponse])
def list_all_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.STAFF)),
):
    orders = list_orders(db)
    return [
        build_order_response(order, get_order_items(db, order.id))
        for order in orders
    ]


@router.get("/me", response_model=list[OrderResponse])
def list_my_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    orders = list_orders_for_user(db, current_user.id)
    return [
        build_order_response(order, get_order_items(db, order.id))
        for order in orders
    ]


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order = get_order_by_id(db, order_id)

    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )

    if current_user.role == UserRole.CUSTOMER and order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own orders",
        )

    return build_order_response(order, get_order_items(db, order.id))


@router.patch("/{order_id}/status", response_model=OrderResponse)
def change_order_status(
    order_id: str,
    request: OrderStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.STAFF)),
):
    order = get_order_by_id(db, order_id)

    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )

    updated_order = update_order_status(db, order, request.status)
    return build_order_response(updated_order, get_order_items(db, updated_order.id))
