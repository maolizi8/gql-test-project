from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import CartItem, Product
from ..schemas import CartAddIn, CartItemOut, CartOut, CartUpdateIn

router = APIRouter(prefix="/api/cart", tags=["cart"])


def _load_cart(db: Session, user_id: int) -> CartOut:
    items = db.query(CartItem).filter(CartItem.user_id == user_id).all()
    out = []
    total = 0.0
    for it in items:
        p = it.product
        subtotal = round(p.price * it.quantity, 2)
        total += subtotal
        out.append(
            CartItemOut(
                id=it.id,
                product_id=it.product_id,
                product_name=p.name,
                price=p.price,
                quantity=it.quantity,
                subtotal=subtotal,
            )
        )
    return CartOut(items=out, total_amount=round(total, 2))


@router.get("", response_model=CartOut)
def get_cart(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    return _load_cart(db, current_user["id"])


@router.post("", response_model=CartOut)
def add_to_cart(
    data: CartAddIn,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    product = db.query(Product).filter(Product.id == data.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="商品不存在")
    if product.stock < 1:
        raise HTTPException(status_code=400, detail="商品库存不足")

    item = (
        db.query(CartItem)
        .filter(CartItem.user_id == current_user["id"], CartItem.product_id == data.product_id)
        .first()
    )
    if item:
        new_qty = min(item.quantity + data.quantity, 99)
        if new_qty > product.stock:
            raise HTTPException(status_code=400, detail="超出商品库存数量")
        item.quantity = new_qty
    else:
        if data.quantity > product.stock:
            raise HTTPException(status_code=400, detail="超出商品库存数量")
        item = CartItem(user_id=current_user["id"], product_id=data.product_id, quantity=data.quantity)
        db.add(item)
    db.commit()
    return _load_cart(db, current_user["id"])


@router.put("/{item_id}", response_model=CartOut)
def update_cart_item(
    item_id: int,
    data: CartUpdateIn,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = (
        db.query(CartItem)
        .filter(CartItem.id == item_id, CartItem.user_id == current_user["id"])
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="购物车条目不存在")
    if item.product.stock < data.quantity:
        raise HTTPException(status_code=400, detail="超出商品库存数量")
    item.quantity = data.quantity
    db.commit()
    return _load_cart(db, current_user["id"])


@router.delete("/{item_id}", response_model=CartOut)
def delete_cart_item(
    item_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = (
        db.query(CartItem)
        .filter(CartItem.id == item_id, CartItem.user_id == current_user["id"])
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="购物车条目不存在")
    db.delete(item)
    db.commit()
    return _load_cart(db, current_user["id"])
