import json
import os
from pathlib import Path


DB_PATH = Path.home() / ".mineral_collection.json"


def load_data():
    if not DB_PATH.exists():
        return {"items": [], "next_id": 1}
    with open(DB_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    if "items" not in data:
        data["items"] = []
    if "next_id" not in data:
        data["next_id"] = max([item["id"] for item in data["items"]], default=0) + 1
    return data


def save_data(data):
    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_all_items():
    data = load_data()
    return data["items"]


def get_item_by_id(item_id):
    items = get_all_items()
    for item in items:
        if item["id"] == item_id:
            return item
    return None


def add_item(item):
    data = load_data()
    item["id"] = data["next_id"]
    data["items"].append(item)
    data["next_id"] += 1
    save_data(data)
    return item["id"]


def remove_item(item_id):
    data = load_data()
    data["items"] = [item for item in data["items"] if item["id"] != item_id]
    save_data(data)


def update_item(item_id, updates):
    data = load_data()
    for item in data["items"]:
        if item["id"] == item_id:
            item.update(updates)
            save_data(data)
            return True
    return False
