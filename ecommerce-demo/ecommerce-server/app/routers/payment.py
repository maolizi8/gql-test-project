import secrets
import time
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from ..deps import CurrentUser, DbSession
from ..models import Order, Payment
from ..schemas import PaymentOut, PaymentRequest

router = APIRouter(prefix="/payments", tags=["payments"])

SUCCESS = "success"
FAILURE = "failure"
TIMEOUT = "timeout"

TIMEOUT_SECONDS = 3


def roll_outcome() -> str:
    """60% 成功、25% 失败、15% 超时，模拟真实支付网关。"""
    value = secrets.randbelow(100)
    if value < 60:
        return SUCCESS
    if value < 85:
        return FAILURE
    return TIMEOUT


@router.post("/mock", response_model=PaymentOut)
def mock_payment(payload: PaymentRequest, user: CurrentUser, db: DbSession) -> PaymentOut:
    order = db.scalar(
        select(Order)
        .options(selectinload(Order.items))
        .where(Order.id == payload.order_id, Order.user_id == user.id)
    )
    if order is None:
        raise HTTPException(status_code=404, detail="订单不存在")
    if order.status == "paid":
        raise HTTPException(status_code=400, detail="订单已支付，请勿重复支付")
    if order.status not in ("pending_payment", "payment_failed"):
        raise HTTPException(status_code=400, detail="当前订单状态不可支付")

    outcome = roll_outcome()
    payment = Payment(
        order_id=order.id,
        amount_cents=order.total_cents,
        status="processing",
        transaction_no=f"MOCK{datetime.now(timezone.utc):%Y%m%d%H%M%S}{secrets.randbelow(9000) + 1000}",
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)

    if outcome == TIMEOUT:
        time.sleep(TIMEOUT_SECONDS)
        payment.status = TIMEOUT
        payment.message = "支付网关响应超时，订单仍待支付"
        db.commit()
        raise HTTPException(
            status_code=504,
            detail="支付网关超时：订单仍为待支付，可稍后重试",
        )

    if outcome == FAILURE:
        payment.status = FAILURE
        payment.message = "支付失败：银行返回余额不足或风控拦截"
        order.status = "payment_failed"
        db.commit()
        return PaymentOut(
            payment_id=payment.id,
            order_id=order.id,
            order_no=order.order_no,
            status=FAILURE,
            transaction_no=payment.transaction_no,
            message=payment.message,
            order_status=order.status,
        )

    payment.status = SUCCESS
    payment.message = "支付成功"
    order.status = "paid"
    order.paid_at = datetime.now(timezone.utc)
    db.commit()

    return PaymentOut(
        payment_id=payment.id,
        order_id=order.id,
        order_no=order.order_no,
        status=SUCCESS,
        transaction_no=payment.transaction_no,
        message=payment.message,
        order_status=order.status,
    )
