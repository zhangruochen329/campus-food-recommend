"""Import restaurant data from the provided Excel workbook.

The workbook is arranged by columns: row 1 contains shop names, and rows 2+
contain representative dishes for each shop.
"""

import math
import re
import sys
from pathlib import Path

from openpyxl import load_workbook

from app import app
from models import db, Restaurant, Comment, Favorite, History


TYPE_RULES = [
    ("咖啡", "咖啡饮品"),
    ("幸运咖", "咖啡饮品"),
    ("茶", "茶饮甜品"),
    ("蜜雪", "茶饮甜品"),
    ("甜啦啦", "茶饮甜品"),
    ("轻食", "轻食"),
    ("寿司", "日料寿司"),
    ("韩式", "韩式料理"),
    ("朝鲜族", "韩式料理"),
    ("炸鸡", "炸鸡烧烤"),
    ("鸡排", "炸鸡烧烤"),
    ("烧烤", "炸鸡烧烤"),
    ("汉堡", "汉堡快餐"),
    ("塔斯汀", "汉堡快餐"),
    ("麻辣烫", "麻辣烫冒菜"),
    ("冒菜", "麻辣烫冒菜"),
    ("麻辣拌", "麻辣烫冒菜"),
    ("拉面", "面食粉面"),
    ("拌面", "面食粉面"),
    ("螺蛳粉", "面食粉面"),
    ("米粉", "面食粉面"),
    ("米线", "面食粉面"),
    ("饺子", "饺子馄饨"),
    ("粥", "粥铺早餐"),
    ("小吃", "特色小吃"),
    ("爆肚", "特色小吃"),
    ("烤鸭", "特色小吃"),
    ("炒米粉", "新疆风味"),
    ("东北", "东北菜"),
    ("饭盒", "快餐便当"),
    ("盖饭", "快餐便当"),
    ("猪脚饭", "快餐便当"),
    ("鸡米饭", "快餐便当"),
]


def infer_type(name, dishes):
    text = f"{name} {' '.join(dishes)}"
    for keyword, food_type in TYPE_RULES:
        if keyword in text:
            return food_type
    return "校园美食"


def infer_price(food_type, index):
    base = {
        "咖啡饮品": 14,
        "茶饮甜品": 10,
        "轻食": 28,
        "日料寿司": 22,
        "韩式料理": 26,
        "炸鸡烧烤": 24,
        "汉堡快餐": 23,
        "麻辣烫冒菜": 25,
        "面食粉面": 20,
        "饺子馄饨": 22,
        "粥铺早餐": 16,
        "特色小吃": 18,
        "新疆风味": 24,
        "东北菜": 32,
        "快餐便当": 24,
    }.get(food_type, 22)
    return base + (index % 4) * 2


def split_name_address(raw_name):
    text = str(raw_name).strip()
    text = text.replace("(", "（").replace(")", "）")

    coord = None
    coord_match = re.search(r"（\s*([+-]?\d+(?:\.\d+)?)\s*[，,]\s*([+-]?\d+(?:\.\d+)?)\s*）\s*$", text)
    if coord_match:
        first = float(coord_match.group(1))
        second = float(coord_match.group(2))
        coord = (first, second)
        text = text[:coord_match.start()].strip()

    matches = list(re.finditer(r"（(.+?)）", text))
    if matches:
        match = matches[-1]
        name = text[:match.start()].strip()
        address = match.group(1).strip()
    else:
        idx = text.find("蓬莱区")
        if idx > 0:
            name = text[:idx].strip()
            address = text[idx:].strip("） ")
        else:
            name = text
            address = ""

    if address and not address.startswith("山东省"):
        address = f"山东省烟台市{address}"
    return name, address, coord


def read_workbook(path):
    workbook = load_workbook(path, data_only=True)
    sheet = workbook[workbook.sheetnames[0]]
    shops = []
    for col in range(1, sheet.max_column + 1):
        raw_name = sheet.cell(1, col).value
        if not raw_name:
            continue
        name, address, coord = split_name_address(raw_name)
        dishes = [
            str(sheet.cell(row, col).value).strip()
            for row in range(2, sheet.max_row + 1)
            if sheet.cell(row, col).value
        ]
        shops.append((name, address, coord, dishes))
    return shops


def import_restaurants(path):
    shops = read_workbook(path)
    with app.app_context():
        Comment.query.delete()
        Favorite.query.delete()
        History.query.delete()
        Restaurant.query.delete()

        for index, (name, address, coord, dishes) in enumerate(shops):
            food_type = infer_type(name, dishes)
            signature = dishes[0] if dishes else "招牌套餐"
            description = (
                f"{name}位于{address or '山东省烟台市蓬莱区海滨西路1001号烟台科技学院周边'}，"
                f"代表菜品包括：{'、'.join(dishes[:5])}。推荐尝试{signature}。"
            )
            restaurant = Restaurant(
                name=name,
                type=food_type,
                address=address or "缺少准确地址，请在 Excel 中补充",
                latitude=coord[0] if coord else 0,
                longitude=coord[1] if coord else 0,
                score=round(4.1 + (index % 8) * 0.1, 1),
                price=infer_price(food_type, index),
                image=f"/static/images/restaurant{(index % 10) + 1}.jpg",
                description=description,
                phone=f"0535-66{index + 1:04d}",
                business_hours="09:00-22:30",
                view_count=800 + index * 37,
            )
            db.session.add(restaurant)

        db.session.commit()
        return len(shops)


if __name__ == "__main__":
    excel_path = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    if not excel_path or not excel_path.exists():
        raise SystemExit("Usage: python import_excel_restaurants.py <excel_path>")
    count = import_restaurants(excel_path)
    print(f"Imported {count} restaurants from {excel_path}")
