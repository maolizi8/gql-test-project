import asyncio
import random
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import Order
from ..schemas import PaymentIn

router = APIRouter(prefix="/api/payment", tags=["payment"])

FAIL_REASONS = ["余额不足", "银行卡风控拦截", "支付渠道繁忙", "交易限额超限"]


@router.post("/pay")
async def pay(
    data: PaymentIn,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Mock 支付网关。

    - mock_result 不传：随机结果（success 60% / fail 30% / timeout 10%）
    - mock_result=success/fail/timeout：强制指定结果，方便测试用例稳定复现
    """
    order = (
        db.query(Order)
        .filter(Order.id == data.order_id, Order.user_id == current_user["id"])
        .first()
    )
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    if order.status == "PAID":
        raise HTTPException(status_code=400, detail="订单已支付，请勿重复支付")
    if order.status == "CLOSED":
        raise HTTPException(status_code=400, detail="订单已关闭")

    if data.mock_result == "timeout":
        result = "timeout"
    elif data.mock_result in ("success", "fail"):
        result = data.mock_result
    else:
        roll = random.random()
        result = "success" if roll < 0.6 else ("fail" if roll < 0.9 else "timeout")

    if result == "timeout":
        # 模拟支付网关无响应：挂起 5 秒后返回超时
        await asyncio.sleep(5)
        return JSONResponse(
            status_code=408,
            content={
                "status": "timeout",
                "detail": "支付网关请求超时，请稍后重试",
                "order_id": order.id,
            },
        )

    if result == "success":
        order.status = "PAID"
        order.paid_at = datetime.utcnow()
        db.commit()
        return {
            "status": "success",
            "detail": "支付成功",
            "order_id": order.id,
            "amount": order.total_amount,
            "paid_at": order.paid_at.strftime("%Y-%m-%d %H:%M:%S"),
        }

    reason = random.choice(FAIL_REASONS)
    return {
        "status": "failed",
        "detail": f"支付失败：{reason}",
        "order_id": order.id,
        "reason": reason,
    }
