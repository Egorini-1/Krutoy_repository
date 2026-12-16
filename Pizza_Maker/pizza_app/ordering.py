import uuid
from datetime import datetime

from pizza_app.config import (ADULT_MENU,INVENTORY_FILE,KIDS_MENU,PIZZA_MENU,)
from pizza_app.inventory import count_required_stock, show_shortages
from pizza_app.storage import (load_inventory,load_orders,save_json,)
from pizza_app.validation import age_group, ask_int


def show_menu(person):
    extra_menu = (KIDS_MENU if person["age"] <= 7 else ADULT_MENU)
    categories = {"Пицца": PIZZA_MENU,**extra_menu,}
    selected_items = []

    while True:
        category_names = list(categories.keys())

        print(f"Меню для {person['name']}:")
        for number, category_name in enumerate(
            category_names,
            start=1,):
            print(f"{number}. {category_name}")
        print("0. Закончить выбор")

        choice = ask_int("Выберите меню: ",0,len(category_names),)

        if choice == 0:
            return selected_items

        category_name = category_names[choice - 1]
        menu = categories[category_name]

        print(f"Меню «{category_name}»:")
        for number, item in menu.items():
            print(
                f"{number}. {item['name']}: {item['price']} ₽")
        print("0. Назад")

        item_choice = ask_int("Выберите позицию: ", 0, len(menu))

        if item_choice == 0:
            continue

        item = menu[str(item_choice)]
        quantity = ask_int("Количество: ", minimum=1)

        selected_item = {"name": item["name"],"price": item["price"],"quantity": quantity,"subtotal": item["price"] * quantity,"category": category_name,}

        if "ingredients" in item:
            selected_item["ingredients"] = item["ingredients"]

        selected_items.append(selected_item)
        print(f"Добавлено: {item['name']} × {quantity}")


def choose_payment(total):
    print(f"Итоговая сумма: {total} ₽")

    while True:
        method = input("Оплата (наличные/карта): ").strip().lower()

        if method in ("наличные", "наличными"):
            while True:
                received = ask_int("Сколько денег передаёте? ₽: ",minimum=0,)

                if received < total:
                    print(f"Не хватает {total - received} ₽")
                    continue

                change = received - total
                print(f"Оплата принята. Сдача: {change} ₽")

                return {"method": "наличные","cash_received": received,"change": change,}

        if method in ("карта", "картой"):
            print("Оплата картой программой не обрабатывается")
            return {"method": "карта","status": "платёж не обработан",}

        print("Введите «наличные» или «карта»")


def create_order():
    customers = []
    people_count = ask_int("Сколько человек в заказе? ",minimum=1,)

    for number in range(1, people_count + 1):
        print(f"\nУчастник №{number}")
        name = input("Имя: ").strip()

        while not name:
            print("Имя не должно быть пустым")
            name = input("Имя: ").strip()

        age = ask_int("Возраст: ", minimum=0, maximum=120)

        person = {
            "name": name,
            "age": age,
            "age_group": age_group(age),
        }
        person["items"] = show_menu(person)
        customers.append(person)

    total = sum(
        item["subtotal"]
        for customer in customers
        for item in customer["items"])

    if total == 0:
        print("Заказ пустой")
        return

    try:
        inventory = load_inventory()
    except (OSError, RuntimeError) as error:
        print(f"Не удалось прочитать остатки: {error}")
        return

    required = count_required_stock(customers)
    shortages = show_shortages(inventory, required)

    if shortages:
        print("Заказ нельзя оформить — не хватает:")
        for shortage in shortages:
            print(f"— {shortage}")
        return

    payment = choose_payment(total)

    for section, items in required.items():
        for name, amount in items.items():
            inventory[section][name] -= amount

    order = {"id": uuid.uuid4().hex[:8],"created_at": datetime.now().astimezone().isoformat(timespec="seconds"),"customers": customers,"total": total,"payment": payment,}

    try:
        save_json(INVENTORY_FILE, inventory)

        orders = load_orders()
        orders.append(order)
        save_json( __import__("pizza_app.config",fromlist=["ORDERS_FILE"],).ORDERS_FILE,orders[-5:],)
    except (OSError, RuntimeError) as error:
        print(f"Не удалось сохранить данные: {error}")
        return

    print("Спасибо за заказ!")