from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.database import get_db
from app.models.cart import Cart
from app.models.product import Product
from app.models.user import User


router = APIRouter()


# =========================================================
# ADD PRODUCT TO CART
# =========================================================

@router.post("/", status_code=status.HTTP_201_CREATED)
def add_to_cart(
    product_id: str,
    quantity: int = 1,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role.value != "customer":
        raise HTTPException(
            status_code=403,
            detail="Only customers can use the cart",
        )

    if quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be greater than 0",
        )

    product = (
        db.query(Product)
        .filter(Product.id == product_id)
        .first()
    )

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found",
        )

    if product.stock < quantity:
        raise HTTPException(
            status_code=400,
            detail="Not enough stock available",
        )

    existing_item = (
        db.query(Cart)
        .filter(
            Cart.user_id == current_user.id,
            Cart.product_id == product_id,
        )
        .first()
    )

    if existing_item:
        new_quantity = existing_item.quantity + quantity

        if new_quantity > product.stock:
            raise HTTPException(
                status_code=400,
                detail="Requested quantity exceeds available stock",
            )

        existing_item.quantity = new_quantity

        db.commit()
        db.refresh(existing_item)

        return {
            "message": "Cart quantity updated",
            "cart_item": {
                "id": existing_item.id,
                "user_id": existing_item.user_id,
                "product_id": existing_item.product_id,
                "quantity": existing_item.quantity,
            },
        }

    cart_item = Cart(
        user_id=current_user.id,
        product_id=product_id,
        quantity=quantity,
    )

    db.add(cart_item)
    db.commit()
    db.refresh(cart_item)

    return {
        "message": "Product added to cart",
        "cart_item": {
            "id": cart_item.id,
            "user_id": cart_item.user_id,
            "product_id": cart_item.product_id,
            "quantity": cart_item.quantity,
        },
    }


# =========================================================
# GET CURRENT USER CART
# =========================================================

@router.get("/")
def get_cart(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role.value != "customer":
        raise HTTPException(
            status_code=403,
            detail="Only customers can view the cart",
        )

    cart_items = (
        db.query(Cart)
        .filter(Cart.user_id == current_user.id)
        .all()
    )

    result = []

    for item in cart_items:

        product = (
            db.query(Product)
            .filter(Product.id == item.product_id)
            .first()
        )

        result.append(
            {
                "id": item.id,
                "user_id": item.user_id,
                "product_id": item.product_id,
                "quantity": item.quantity,
                "product": (
                    {
                        "id": product.id,
                        "name": product.name,
                        "price": float(product.price),
                        "stock": product.stock,
                    }
                    if product
                    else None
                ),
            }
        )

    return {
        "items": result,
        "total_items": len(result),
    }


# =========================================================
# UPDATE CART ITEM
# =========================================================

@router.put("/{cart_item_id}")
def update_cart_item(
    cart_item_id: str,
    quantity: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role.value != "customer":
        raise HTTPException(
            status_code=403,
            detail="Only customers can update the cart",
        )

    if quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be greater than 0",
        )

    cart_item = (
        db.query(Cart)
        .filter(
            Cart.id == cart_item_id,
            Cart.user_id == current_user.id,
        )
        .first()
    )

    if not cart_item:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found",
        )

    product = (
        db.query(Product)
        .filter(Product.id == cart_item.product_id)
        .first()
    )

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found",
        )

    if quantity > product.stock:
        raise HTTPException(
            status_code=400,
            detail="Requested quantity exceeds available stock",
        )

    cart_item.quantity = quantity

    db.commit()
    db.refresh(cart_item)

    return {
        "message": "Cart item updated successfully",
        "cart_item": {
            "id": cart_item.id,
            "user_id": cart_item.user_id,
            "product_id": cart_item.product_id,
            "quantity": cart_item.quantity,
        },
    }


# =========================================================
# DELETE CART ITEM
# =========================================================

@router.delete("/{cart_item_id}")
def remove_from_cart(
    cart_item_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role.value != "customer":
        raise HTTPException(
            status_code=403,
            detail="Only customers can remove items from the cart",
        )

    cart_item = (
        db.query(Cart)
        .filter(
            Cart.id == cart_item_id,
            Cart.user_id == current_user.id,
        )
        .first()
    )

    if not cart_item:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found",
        )

    db.delete(cart_item)
    db.commit()

    return {
        "message": "Product removed from cart successfully"
    }