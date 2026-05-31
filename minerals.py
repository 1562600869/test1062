from datetime import datetime
from storage import (
    add_item,
    get_all_items,
    get_item_by_id,
    update_item,
)

MINERALS = ["石英", "方解石", "萤石", "黄铁矿", "电气石", "其他"]
QUALITIES = ["博物馆级", "顶级", "精品", "普品"]
STATUS_NORMAL = "正常"
STATUS_EXCHANGED_OUT = "已换出"


def validate_mineral(mineral):
    if mineral not in MINERALS:
        raise ValueError(f"矿物必须是以下之一: {', '.join(MINERALS)}")


def validate_quality(quality):
    if quality not in QUALITIES:
        raise ValueError(f"品质必须是以下之一: {', '.join(QUALITIES)}")


def validate_purchase_price(price):
    if not isinstance(price, int) or price < 0:
        raise ValueError("购入价格必须是非负整数")


def get_active_items():
    items = get_all_items()
    return [item for item in items if item.get("status", STATUS_NORMAL) == STATUS_NORMAL]


def cmd_add(name, mineral, origin, quality, weight, purchase_price):
    validate_mineral(mineral)
    validate_quality(quality)
    validate_purchase_price(purchase_price)

    item = {
        "name": name,
        "mineral": mineral,
        "origin": origin,
        "quality": quality,
        "weight": weight,
        "purchase_price": purchase_price,
        "status": STATUS_NORMAL,
        "exchange_record": None,
        "created_at": datetime.now().isoformat(),
    }
    item_id = add_item(item)
    print(f"已添加 #{item_id} {name}")
    return item_id


def cmd_exchange(out_id, in_name, mineral, origin, quality, weight, partner, date):
    out_id = int(out_id)
    out_item = get_item_by_id(out_id)
    if not out_item:
        raise ValueError(f"未找到 ID 为 {out_id} 的藏品")
    if out_item.get("status", STATUS_NORMAL) == STATUS_EXCHANGED_OUT:
        raise ValueError(f"藏品 #{out_id} {out_item['name']} 已被换出，不能再次交换")

    validate_mineral(mineral)
    validate_quality(quality)

    update_item(out_id, {
        "status": STATUS_EXCHANGED_OUT,
        "exchanged_out_to": partner,
        "exchanged_out_date": date,
        "exchanged_for": in_name,
    })

    exchange_record = {
        "partner": partner,
        "date": date,
        "out_name": out_item["name"],
        "out_id": out_id,
    }

    in_item = {
        "name": in_name,
        "mineral": mineral,
        "origin": origin,
        "quality": quality,
        "weight": weight,
        "purchase_price": 0,
        "status": STATUS_NORMAL,
        "exchange_record": exchange_record,
        "created_at": datetime.now().isoformat(),
    }

    in_id = add_item(in_item)
    print(f"已交换: 换出 #{out_id} {out_item['name']} (状态: 已换出), 换入 #{in_id} {in_name}")
    return in_id


def cmd_stats():
    items = get_active_items()
    if not items:
        print("暂无藏品")
        return

    mineral_counts = {}
    quality_counts = {}
    total_value = 0

    for item in items:
        m = item["mineral"]
        mineral_counts[m] = mineral_counts.get(m, 0) + 1
        q = item["quality"]
        quality_counts[q] = quality_counts.get(q, 0) + 1
        total_value += item["purchase_price"]

    print("=== 收藏统计 ===")
    print(f"总藏品数: {len(items)}")
    print()
    print("各矿物数量:")
    for m in MINERALS:
        count = mineral_counts.get(m, 0)
        if count > 0:
            print(f"  {m}: {count}")
    print()
    print("各品质数量:")
    for q in QUALITIES:
        count = quality_counts.get(q, 0)
        if count > 0:
            print(f"  {q}: {count}")
    print()
    print(f"总价值: {total_value} 分 ({total_value / 100:.2f} 元)")


def cmd_showcase():
    items = get_active_items()
    if not items:
        print("暂无藏品")
        return

    sorted_items = sorted(items, key=lambda x: x["purchase_price"], reverse=True)
    top5 = sorted_items[:5]

    print("=== Top 5 估值最高 ===")
    for i, item in enumerate(top5, 1):
        value_yuan = item["purchase_price"] / 100
        exchange_note = ""
        if item.get("exchange_record"):
            rec = item["exchange_record"]
            exchange_note = f" [交换自 {rec['partner']} {rec['date']}]"
        print(f"{i}. #{item['id']} {item['name']}")
        print(f"   矿物: {item['mineral']} | 产地: {item['origin']} | 品质: {item['quality']}")
        print(f"   重量: {item['weight']} 克 | 估值: {value_yuan:.2f} 元{exchange_note}")


def cmd_search(keyword):
    items = get_active_items()
    if not items:
        print("暂无藏品")
        return

    keyword = keyword.lower()
    results = []
    for item in items:
        if keyword in item["mineral"].lower() or keyword in item["origin"].lower():
            results.append(item)

    if not results:
        print(f"未找到包含 '{keyword}' 的藏品")
        return

    print(f"=== 搜索结果: 共 {len(results)} 件 ===")
    for item in results:
        value_yuan = item["purchase_price"] / 100
        exchange_note = ""
        if item.get("exchange_record"):
            rec = item["exchange_record"]
            exchange_note = f" [交换自 {rec['partner']}]"
        print(f"#{item['id']} {item['name']}")
        print(f"  矿物: {item['mineral']} | 产地: {item['origin']} | 品质: {item['quality']}")
        print(f"  重量: {item['weight']} 克 | 估值: {value_yuan:.2f} 元{exchange_note}")
