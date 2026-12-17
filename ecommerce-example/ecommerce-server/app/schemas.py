from pydantic import BaseModel, Field


# ---------- auth ----------
class RegisterIn(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=64)
    nickname: str = Field(default="", max_length=50)


class LoginIn(BaseModel):
    username: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    nickname: str


class UserOut(BaseModel):
    id: int
    username: str
    nickname: str

    class Config:
        from_attributes = True


# ---------- product ----------
class ProductOut(BaseModel):
    id: int
    name: str
    description: str
    price: float
    stock: int
    cover: str

    class Config:
        from_attributes = True


# ---------- cart ----------
class CartAddIn(BaseModel):
    product_id: int
    quantity: int = Field(default=1, ge=1, le=99)


class CartUpdateIn(BaseModel):
    quantity: int = Field(ge=1, le=99)


class CartItemOut(BaseModel):
    id: int
    product_id: int
    product_name: str
    price: float
    quantity: int
    subtotal: float


class CartOut(BaseModel):
    items: list[CartItemOut]
    total_amount: float


# ---------- order ----------
class OrderItemOut(BaseModel):
    id: int
    product_id: int
    product_name: str
    price: float
    quantity: int

    class Config:
        from_attributes = True


class OrderOut(BaseModel):
    id: int
    total_amount: float
    status: str
    created_at: str
    paid_at: str | None = None
    items: list[OrderItemOut]


# ---------- payment ----------
class PaymentIn(BaseModel):
    order_id: int
    # 可选：success / fail / timeout。不传则随机（success 60% / fail 30% / timeout 10%）
    mock_result: str | None = Field(default=None, pattern="^(success|fail|timeout)$")
