from pizza_app.storage import load_inventory, save_json
from pizza_app.config import INVENTORY_FILE
from pizza_app.validation import ask_int


def count_required_stock(customers):
    required = {
        "ingredients": {},
        "products": {},
    }

    for customer in customers:
        for item in customer["items"]:
            if item["category"] == "Пицца":
                for ingredient in item["ingredients"]:
                    required["ingredients"][ingredient] = (required["ingredients"].get(ingredient, 0)+ item["quantity"])
            else:
                name = item["name"]
                required["products"][name] = (required["products"].get(name, 0)+ item["quantity"])

    return required


def show_shortages(inventory, required):
    shortages = []

    for section, items in required.items():
        for name, needed in items.items():
            available = inventory[section].get(name, 0)

            if available < needed:
                shortages.append(f"{name}: нужно {needed}, в наличии {available}")

    return shortages


def manage_inventory():
    try:
        inventory = load_inventory()
    except (OSError, RuntimeError) as error:
        print(f"Не удалось загрузить остатки: {error}")
        return

    sections = {
        "1": ("ingredients", "Ингредиенты"),
        "2": ("products", "Напитки и фритюр"),
    }

    while True:
        print("Остатки")
        print("1. Ингредиенты")
        print("2. Напитки и фритюр")
        print("0. Назад")

        section_choice = ask_int("Выберите раздел: ", 0, 2)

        if section_choice == 0:
            return

        section, title = sections[str(section_choice)]
        names = list(inventory[section].keys())

        print(f"{title}:")
        for number, name in enumerate(names, start=1):
            print(f"{number}. {name} — {inventory[section][name]}")

        print("0. Назад")
        item_choice = ask_int("Выберите позицию: ",0,len(names),)

        if item_choice == 0:
            continue

        name = names[item_choice - 1]

        print("1. Добавить")
        print("2. Списать")
        action = ask_int("Действие: ", 1, 2)
        amount = ask_int("Количество: ", minimum=1)

        if action == 1:
            inventory[section][name] += amount
        elif amount <= inventory[section][name]:
            inventory[section][name] -= amount
        else:
            print(f"В наличии только {inventory[section][name]}")
            continue

        try:
            save_json(INVENTORY_FILE, inventory)
            print(f"Новый остаток: {inventory[section][name]}")
        except OSError as error:
            print(f"Не удалось сохранить остатки: {error}")
            return