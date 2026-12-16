def ask_int(prompt, minimum=None, maximum=None):
    while True:
        try:
            number = int(input(prompt))
        except ValueError:
            print("Введите целое число")
            continue

        if minimum is not None and number < minimum:
            print(f"Число должно быть не меньше {minimum}")
            continue

        if maximum is not None and number > maximum:
            print(f"Число должно быть не больше {maximum}")
            continue

        return number


def age_group(age):
    return "детское" if age <= 7 else "взрослое"