from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..deps import CurrentUser, DbSession
from ..models import CartItem, Product, User
from ..schemas import CartItemCreate, CartItemOut, CartItemUpdate, CartOut, ProductOut

router = APIRouter(prefix="/cart", tags=["cart"])


def build_cart(db: Session, user: User) -> CartOut:
    items = db.scalars(
        select(CartItem)
        .options(selectinload(CartItem.product))
        .where(CartItem.user_id == user.id)
        .order_by(CartItem.created_at.desc())
    ).all()

    out_items = [
        CartItemOut(
            id=item.id,
            quantity=item.quantity,
            product=ProductOut.model_validate(item.product),
            subtotal_cents=item.product.price_cents * item.quantity,
        )
        for item in items
    ]
    return CartOut(
        items=out_items,
        total_quantity=sum(i.quantity for i in out_items),
        total_cents=sum(i.subtotal_cents for i in out_items),
    )


@router.get("", response_model=CartOut)
def get_cart(user: CurrentUser, db: DbSession) -> CartOut:
    return build_cart(db, user)


@router.post("", response_model=CartOut)
def add_to_cart(payload: CartItemCreate, user: CurrentUser, db: DbSession) -> CartOut:
    product = db.get(Product, payload.product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="商品不存在")

    item = db.scalar(
        select(CartItem).where(
            CartItem.user_id == user.id, CartItem.product_id == product.id
        )
    )
    new_quantity = (item.quantity if item else 0) + payload.quantity
    if new_quantity > product.stock:
        raise HTTPException(status_code=400, detail="库存不足")

    if item:
        item.quantity = new_quantity
    else:
        db.add(CartItem(user_id=user.id, product_id=product.id, quantity=payload.quantity))
    db.commit()

    return build_cart(db, user)


@router.patch("/{item_id}", response_model=CartOut)
def update_cart_item(
    item_id: int, payload: CartItemUpdate, user: CurrentUser, db: DbSession
) -> CartOut:
    item = db.scalar(
        select(CartItem).where(CartItem.id == item_id, CartItem.user_id == user.id)
    )
    if item is None:
        raise HTTPException(status_code=404, detail="购物车条目不存在")
    if payload.quantity > item.product.stock:
        raise HTTPException(status_code=400, detail="库存不足")

    item.quantity = payload.quantity
    db.commit()
    return build_cart(db, user)


@router.delete("/{item_id}", response_model=CartOut)
def remove_cart_item(item_id: int, user: CurrentUser, db: DbSession) -> CartOut:
    item = db.scalar(
        select(CartItem).where(CartItem.id == item_id, CartItem.user_id == user.id)
    )
    if item is None:
        raise HTTPException(status_code=404, detail="购物车条目不存在")

    db.delete(item)
    db.commit()
    return build_cart(db, user)


@router.delete("", response_model=CartOut)
def clear_cart(user: CurrentUser, db: DbSession) -> CartOut:
    items = db.scalars(select(CartItem).where(CartItem.user_id == user.id)).all()
    for item in items:
        db.delete(item)
    db.commit()
    return build_cart(db, user)
