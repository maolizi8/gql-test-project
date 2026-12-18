import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    created_at: datetime


class RegisterRequest(BaseModel):
    username: str = Field(min_length=2, max_length=30)
    email: str = Field(max_length=120)
    password: str = Field(min_length=6, max_length=64)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        value = value.strip().lower()
        if not EMAIL_RE.match(value):
            raise ValueError("邮箱格式不正确")
        return value


class LoginRequest(BaseModel):
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    price_cents: int
    image_url: str
    category: str
    stock: int


class ProductPage(BaseModel):
    items: list[ProductOut]
    total: int
    page: int
    page_size: int


class CartItemOut(BaseModel):
    id: int
    quantity: int
    product: ProductOut
    subtotal_cents: int


class CartOut(BaseModel):
    items: list[CartItemOut]
    total_quantity: int
    total_cents: int


class CartItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(default=1, ge=1, le=99)


class CartItemUpdate(BaseModel):
    quantity: int = Field(ge=1, le=99)


class OrderItemOut(BaseModel):
    id: int
    product_id: int
    product_name: str
    image_url: str
    unit_price_cents: int
    quantity: int
    subtotal_cents: int


class OrderOut(BaseModel):
    id: int
    order_no: str
    total_cents: int
    status: str
    created_at: datetime
    paid_at: datetime | None
    items: list[OrderItemOut]


class PaymentRequest(BaseModel):
    order_id: int


class PaymentOut(BaseModel):
    payment_id: int
    order_id: int
    order_no: str
    status: str
    transaction_no: str
    message: str
    order_status: str
