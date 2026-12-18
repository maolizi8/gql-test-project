from urllib.parse import quote

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .models import Product

IMAGE_API = "https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?image_size=square&prompt="

PRODUCTS = [
    {
        "name": "静音机械键盘 K87",
        "description": "87 键紧凑布局，热插拔轴体，三模连接，适合长时间写代码。",
        "price_cents": 49900,
        "category": "数码",
        "stock": 40,
        "prompt": "minimal e-commerce product photo of a compact white mechanical keyboard on a light beige background, soft studio lighting, top view, no text",
    },
    {
        "name": "主动降噪耳机 Air Pro",
        "description": "40dB 主动降噪，单次续航 8 小时，通勤与专注办公都够用。",
        "price_cents": 89900,
        "category": "数码",
        "stock": 25,
        "prompt": "minimal e-commerce product photo of white over-ear noise cancelling headphones on a light grey background, soft shadows, no text",
    },
    {
        "name": "智能手环 5",
        "description": "心率、睡眠、血氧监测，14 天续航，50 米防水。",
        "price_cents": 25900,
        "category": "数码",
        "stock": 60,
        "prompt": "minimal e-commerce product photo of a black smart fitness band with a color screen, light background, studio lighting, no text",
    },
    {
        "name": "便携胶囊咖啡机",
        "description": "一键萃取，兼容主流胶囊，办公室和露营都能喝到现磨口感。",
        "price_cents": 45900,
        "category": "家居",
        "stock": 18,
        "prompt": "minimal e-commerce product photo of a small portable capsule coffee machine in cream color, light background, soft studio light, no text",
    },
    {
        "name": "全光谱护眼台灯",
        "description": "无频闪、可调色温，国 AA 级照度，陪孩子写作业也安心。",
        "price_cents": 32900,
        "category": "家居",
        "stock": 30,
        "prompt": "minimal e-commerce product photo of a modern full spectrum desk lamp, white and wood, warm light, light background, no text",
    },
    {
        "name": "桌面收纳套装",
        "description": "三层抽屉 + 笔筒 + 理线槽，一分钟收拾干净桌面。",
        "price_cents": 8900,
        "category": "家居",
        "stock": 80,
        "prompt": "minimal e-commerce product photo of a white desktop organizer set with drawers and pen holder, light background, no text",
    },
    {
        "name": "通勤双肩包 20L",
        "description": "独立 16 寸电脑仓，防泼水面料，可套行李箱拉杆。",
        "price_cents": 28900,
        "category": "户外",
        "stock": 45,
        "prompt": "minimal e-commerce product photo of a dark grey 20 liter commuter backpack, light background, studio lighting, no text",
    },
    {
        "name": "保温运动水壶 750ml",
        "description": "316 不锈钢内胆，保冷 24 小时，单手开盖。",
        "price_cents": 12900,
        "category": "户外",
        "stock": 100,
        "prompt": "minimal e-commerce product photo of a matte green insulated sports water bottle 750ml, light background, no text",
    },
    {
        "name": "折叠露营椅",
        "description": "铝合金骨架，承重 120kg，收起后只有雨伞大小。",
        "price_cents": 19900,
        "category": "户外",
        "stock": 35,
        "prompt": "minimal e-commerce product photo of a compact folding camping chair, dark green fabric, light background, no text",
    },
]


def image_url(prompt: str) -> str:
    return IMAGE_API + quote(prompt, safe="")


def seed_products(db: Session) -> None:
    if db.scalar(select(func.count()).select_from(Product)):
        return

    for item in PRODUCTS:
        db.add(
            Product(
                name=item["name"],
                description=item["description"],
                price_cents=item["price_cents"],
                image_url=image_url(item["prompt"]),
                category=item["category"],
                stock=item["stock"],
            )
        )
    db.commit()
