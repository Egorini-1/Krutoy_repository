import json

from pizza_app.config import(ADULT_MENU, DATA_DIR, INVENTORY_FILE,KIDS_MENU,ORDERS_FILE,PIZZA_MENU,)


def make_empty_inventory():
    ingredients = set()
    products = {}

    for pizza in PIZZA_MENU.values():
        ingredients.update(pizza["ingredients"])

    for menu in (ADULT_MENU, KIDS_MENU):
        for category in menu.values():
            for item in category.values():
                products[item["name"]] = 0

    return {
        "ingredients": {
            name: 0 for name in sorted(ingredients)
        },
        "products": products,
    }


def load_json(path, default):
    if not path.exists():
        return default

    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError as error:
        raise RuntimeError(f"Файл {path} содержит ошибку JSON") from error


def save_json(path, data):
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def load_orders():
    orders = load_json(ORDERS_FILE, [])

    if not isinstance(orders, list):
        raise RuntimeError("В файле заказов должен храниться список")

    return orders


def load_inventory():
    inventory = load_json(INVENTORY_FILE,make_empty_inventory(),)
    defaults = make_empty_inventory()

    if not isinstance(inventory, dict):
        raise RuntimeError("В файле остатков должен храниться объект")

    for section in ("ingredients", "products"):
        if not isinstance(inventory.get(section), dict):
            inventory[section] = {}

        for name, amount in defaults[section].items():
            inventory[section].setdefault(name, amount)

    return inventory