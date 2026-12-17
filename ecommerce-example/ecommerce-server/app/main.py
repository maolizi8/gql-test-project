from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, SessionLocal, engine
from .models import Product
from .routers import cart, orders, payment, products, users

SEED_PRODUCTS = [
    {"name": "机械键盘 K870", "description": "87 键三模机械键盘，红轴，白光", "price": 299.00, "stock": 50},
    {"name": "无线鼠标 M3", "description": "人体工学无线鼠标，800/1600/3200 DPI 三档", "price": 129.00, "stock": 120},
    {"name": "4K 显示器 27 寸", "description": "27 英寸 4K IPS 显示器，Type-C 90W 反向充电", "price": 1899.00, "stock": 30},
    {"name": "USB-C 扩展坞", "description": "8 合 1 扩展坞，HDMI 4K/SD/TF/千兆网口", "price": 199.00, "stock": 80},
    {"name": "降噪耳机 Pro", "description": "主动降噪头戴耳机，续航 40 小时", "price": 899.00, "stock": 45},
    {"name": "桌面升降支架", "description": "铝合金显示器支架，支持 17-32 寸", "price": 259.00, "stock": 60},
    {"name": "编程键鼠垫 XXL", "description": "900x400 超大桌垫，防水锁边", "price": 59.00, "stock": 200},
    {"name": "网络调试转接板", "description": "USB 转串口/网口调试板，测试人挚爱", "price": 89.00, "stock": 100},
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(Product).count() == 0:
            for item in SEED_PRODUCTS:
                db.add(Product(**item))
            db.commit()
    finally:
        db.close()
    yield


app = FastAPI(title="Ecommerce Test Range API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router)
app.include_router(products.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(payment.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
