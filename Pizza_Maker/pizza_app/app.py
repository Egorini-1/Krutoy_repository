import asyncio

from pizza_app.admin import admin_panel
from pizza_app.decorators import async_timed
from pizza_app.ordering import create_order
from pizza_app.validation import ask_int


@async_timed
async def run_order():
    await asyncio.to_thread(create_order)


@async_timed
async def run_admin_panel():
    await asyncio.to_thread(admin_panel)


async def main():
    while True:
        print("Робот Пиццемейкер")
        print("1. Оформить заказ")
        print("2. Панель администратора")
        print("0. Выход")

        choice = await asyncio.to_thread(ask_int,"Выберите действие: ",0,2,)

        if choice == 1:
            await run_order()
        elif choice == 2:
            await run_admin_panel()
        else:
            print("До свидания!")
            break