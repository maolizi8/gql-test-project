from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import CartItem, Order, OrderItem, Product
from ..schemas import OrderOut

router = APIRouter(prefix="/api/orders", tags=["orders"])


def _order_out(order: Order) -> OrderOut:
    return OrderOut(
        id=order.id,
        total_amount=order.total_amount,
        status=order.status,
        created_at=order.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        paid_at=order.paid_at.strftime("%Y-%m-%d %H:%M:%S") if order.paid_at else None,
        items=order.items,
    )


@router.post("", response_model=OrderOut)
def create_order(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """从购物车创建订单：校验库存 → 扣库存 → 生成订单 → 清空购物车"""
    cart_items = db.query(CartItem).filter(CartItem.user_id == current_user["id"]).all()
    if not cart_items:
        raise HTTPException(status_code=400, detail="购物车为空，无法创建订单")

    total = 0.0
    order = Order(user_id=current_user["id"], total_amount=0.0)
    db.add(order)
    db.flush()

    for item in cart_items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        # 埋点：库存校验（测手可以在这里制造"下单时库存不足"的场景）
        if not product or product.stock < item.quantity:
            db.rollback()
            name = product.name if product else f"商品{item.product_id}"
            raise HTTPException(status_code=400, detail=f"「{name}」库存不足，下单失败")
        product.stock -= item.quantity
        order_item = OrderItem(
            order_id=order.id,
            product_id=product.id,
            product_name=product.name,
            price=product.price,
            quantity=item.quantity,
        )
        db.add(order_item)
        total += product.price * item.quantity

    order.total_amount = round(total, 2)
    db.query(CartItem).filter(CartItem.user_id == current_user["id"]).delete()
    db.commit()
    db.refresh(order)
    return _order_out(order)


@router.get("", response_model=list[OrderOut])
def list_orders(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    orders = (
        db.query(Order)
        .filter(Order.user_id == current_user["id"])
        .order_by(Order.id.desc())
        .all()
    )
    return [_order_out(o) for o in orders]


@router.get("/{order_id}", response_model=OrderOut)
def get_order(
    order_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = (
        db.query(Order)
        .filter(Order.id == order_id, Order.user_id == current_user["id"])
        .first()
    )
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    return _order_out(order)
