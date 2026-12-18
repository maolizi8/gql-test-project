import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from ..deps import CurrentUser, DbSession
from ..models import CartItem, Order, OrderItem
from ..schemas import OrderOut

router = APIRouter(prefix="/orders", tags=["orders"])


def generate_order_no() -> str:
    return f"EC{datetime.now(timezone.utc):%Y%m%d%H%M%S}{secrets.randbelow(9000) + 1000}"


def load_order(db, order_id: int, user_id: int) -> Order:
    order = db.scalar(
        select(Order)
        .options(selectinload(Order.items))
        .where(Order.id == order_id, Order.user_id == user_id)
    )
    if order is None:
        raise HTTPException(status_code=404, detail="订单不存在")
    return order


@router.post("", response_model=OrderOut, status_code=201)
def create_order(user: CurrentUser, db: DbSession) -> Order:
    cart_items = db.scalars(
        select(CartItem)
        .options(selectinload(CartItem.product))
        .where(CartItem.user_id == user.id)
    ).all()
    if not cart_items:
        raise HTTPException(status_code=400, detail="购物车为空，无法创建订单")

    for item in cart_items:
        if item.quantity > item.product.stock:
            raise HTTPException(
                status_code=400, detail=f"商品「{item.product.name}」库存不足"
            )

    order = Order(
        order_no=generate_order_no(),
        user_id=user.id,
        total_cents=sum(i.product.price_cents * i.quantity for i in cart_items),
        status="pending_payment",
    )
    for item in cart_items:
        order.items.append(
            OrderItem(
                product_id=item.product_id,
                product_name=item.product.name,
                image_url=item.product.image_url,
                unit_price_cents=item.product.price_cents,
                quantity=item.quantity,
            )
        )

    db.add(order)
    for item in cart_items:
        db.delete(item)
    db.commit()

    return load_order(db, order.id, user.id)


@router.get("", response_model=list[OrderOut])
def list_orders(user: CurrentUser, db: DbSession) -> list[Order]:
    return list(
        db.scalars(
            select(Order)
            .options(selectinload(Order.items))
            .where(Order.user_id == user.id)
            .order_by(Order.id.desc())
        ).all()
    )


@router.get("/{order_id}", response_model=OrderOut)
def get_order(order_id: int, user: CurrentUser, db: DbSession) -> Order:
    return load_order(db, order_id, user.id)
