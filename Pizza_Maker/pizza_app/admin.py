import os

from pizza_app.inventory import manage_inventory
from pizza_app.storage import load_orders
from pizza_app.validation import ask_int


def show_order(order):
    print(f"\nЗаказ №{order.get('id', '—')}({order.get('created_at', 'дата неизвестна')})")

    for customer in order.get("customers", []):
        print(
            f"{customer.get('name', 'Без имени')}, {customer.get('age', '?')} лет:")

        for item in customer.get("items", []):
            print(f"{item.get('name', 'Позиция')} × {item.get('quantity', 0)} — {item.get('subtotal', 0)} ₽")

    print(f"Итого: {order.get('total', 0)} ₽")
    payment = order.get("payment", {})
    print(f"Оплата: {payment.get('method', 'не указана')}")


def admin_panel():
    password = os.environ.get("PIZZA_ADMIN_PASSWORD")

    if not password:
        print("Панель администратора отключена: не задана переменная PIZZA_ADMIN_PASSWORD")
        return

    entered_password = input("Пароль администратора: ")

    if entered_password != password:
        print("Неверный пароль")
        return

    while True:
        print("Панель администратора")
        print("1. История заказов")
        print("2. Управление остатками")
        print("0. Назад")

        choice = ask_int("Выберите действие: ", 0, 2)

        if choice == 0:
            return

        if choice == 2:
            manage_inventory()
            continue

        try:
            orders = load_orders()
        except (OSError, RuntimeError) as error:
            print(f"Не удалось загрузить заказы: {error}")
            continue

        if not orders:
            print("Заказов пока нет")
        else:
            for order in orders:
                show_order(order)