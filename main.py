import os
import json
from typing import Callable, Any


def get_clients(client_id=None) -> dict[str, Any] | None:
    with open("db.json", "r") as file:
        db_json = json.load(file)

    if client_id is not None:
        for client in db_json:
            if client["id"] == client_id:
                return client

        return None

    return db_json


def request_card_number(client: dict[str, Any]) -> str | None:
    if not "cards" in client:
        print("К ваше счету нет привязанных карт")
        raise KeyError

    card_number = input("Введите номер банковской карты: ")

    while True:
        if not card_number.isdigit():
            print("Номер должен состоять только из цифр 0-9")
        else:
            for card in client["cards"]:
                if card["number"] == card_number:
                    request_pin_code(card["pin_code"])
                    return card

            print("Неверный номер карты")

        card_number = input("Введите номер банковской карты: ")


def request_id() -> dict[str, Any] | None:
    user_id = int(input("Введите ваш id: "))

    if not isinstance(user_id, int) or user_id < 0:
        raise ValueError("Неверный id")

    client = get_clients(user_id)
    if not client:
        raise ValueError("Пользователь не найден")
    return client


def check_pin_code_condition(user_pin_code: str, pin_code: str) -> bool:
    return (user_pin_code.isdigit()
            and len(user_pin_code) == 4
            and user_pin_code == pin_code)


def request_pin_code(pin_code) -> None:
    max_attempt = 3

    while max_attempt > 0:
        user_pin_code = input("Введите ваш пин-код: ")

        if not check_pin_code_condition(user_pin_code, pin_code):
            print("Неверный пин-код")
            max_attempt -= 1
            continue
        return
    raise ValueError("Превышен лимит ввода пин-кода")


def ask_number(message: str, amount_money: float | None = None) -> float | None:
    while True:

        user_request = input(message)

        try:
            user_request = float(user_request)

        except ValueError:
            print("Требуется ввести число")
            continue

        if user_request <= 0:
            print("Число должно быть положительным")
            continue

        if amount_money is not None:
            if user_request < amount_money:
                print("Недостаточно средств")
                continue

        return user_request


def request_money(amount_money: float, input_amount: float | None = None) -> float:
    if input_amount is None:
        user_request = ask_number("Введите сумму для снятия: ")
    else:
        user_request = input_amount

    amount_money -= user_request
    print(f"Вы сняли со счета: {user_request:.2f}")
    print(f"Остаток по счету: {amount_money:.2f}")
    return amount_money


def put_money(amount_money: float, input_amount: float | None = None) -> float:
    while True:
        if input_amount is None:
            user_request = input("Введите сумму для пополнения: ")
        else:
            user_request = input_amount
        try:
            user_request = float(user_request)

        except ValueError:
            print("Требуется ввести число")
            continue

        if user_request <= 0:
            print("Сумма должна быть положительной")

        else:
            amount_money += user_request
            print(f"Вы пополнили счет на сумму: {user_request:.2f}")
            print(f"Остаток по счету: {amount_money:.2f}")
            return amount_money


def balance(amount_money: float) -> float:
    print(f"Баланс счета: {amount_money:.2f}")
    print()
    return amount_money


def authorize() -> dict[str, Any]:
    max_attempt = 3
    while max_attempt > 0:
        try:
            client = request_id()
            return client
        except ValueError:
            print("Ошибка авторизации")
            max_attempt -= 1
            continue
    raise ValueError("Исчерпан лимит попыток авторизации")


def choice_bank_account(current_bank_account: str | None, user) -> dict[str, Any]:
    user = user.copy()
    if current_bank_account is not None:
        bank_accounts = list(filter(lambda x: x['id'] != current_bank_account, user["bank_accounts"]))
        user["bank_accounts"] = bank_accounts
    print()
    print("Выберете номер счета для проведения операций:")
    while True:
        user_bank_accounts = user["bank_accounts"]
        for number, bank_account in enumerate(user_bank_accounts, 1):
            print(f"{number}. Номер счета: {bank_account["id"]}, баланс: {bank_account['balance']}")

        print()
        try:
            selected_bank_account = user_bank_accounts[int(input("Укажите номер счета: ")) - 1]

            return selected_bank_account
        except IndexError:
            print("Укажите корректный номер банковского счета. Требуется указать цифру до точки")
            continue


def choice_operation(entity_type: int) -> int:
    """

    :param operation: список доступных операций
    :param entity_type: тип источник денег, 1 - банковская карта, 2 - банковский счет
    :return:
    """
    bank_account_menu = {
        1: "Снятие со счета",
        2: "Пополнение счета",
        3: "Баланс",
        4: "Перевод на бансковский счет",
        0: "Вернуться в главное меню"
    }

    card_menu = {
        1: "Снятие с карты",
        2: "Пополнение карты",
        3: "Баланс",
        4: "Перевод на другую карту",
        5: "Перевод на банковский счет",
        0: "Вернуться в главное меню"
    }
    operations = [card_menu, bank_account_menu][entity_type - 1]

    for number, title in operations.items():
        print(f"{number} - {title}")

    while True:
        try:
            user_request = int(input("Введите номер операции: "))

        except ValueError:
            print("Требуется указать цифру операции")
            continue

        if user_request == 0:
            return 0

        if user_request not in operations:
            print("Нет такой операции")
            print()
            continue

        return user_request


def execute_operation(user_request,
                      current_bank_account,
                      ) -> float:
    current_balance = current_bank_account['balance']
    match user_request:
        case 1:
            return request_money(current_balance)
        case 2:
            return put_money(current_balance)
        case 3:
            return balance(current_balance)
        case _:
            raise ValueError(f"Неизвестная операция - {user_request}")


def save(user, current_bank_account, balance) -> None:
    change_user = user
    change_bank_account = current_bank_account
    new_balance = balance
    for bank_account in change_user["bank_accounts"]:
        if bank_account['id'] == change_bank_account["id"]:
            bank_account["balance"] = new_balance

    temp_db_json = "db_tmp.json"

    with open("db.json", "r") as file:
        db_json = json.load(file)

    for i, u in enumerate(db_json):
        if user["id"] == u["id"]:
            db_json[i] = user

    with open(temp_db_json, "w") as file:
        json.dump(db_json, file, indent=4)

    os.replace(temp_db_json, "db.json")


def menu() -> int:
    print("Выберите вид операций: ")
    print("1 - Операции по карте")
    print("2 - Операции с банковскими счетами")
    print("0 - Завершить работу")
    while True:
        try:
            user_request = int(input("Введите номер операции: "))

        except ValueError:
            print("Требуется указать цифру операции")
            continue

        if user_request == 0:
            return 0

        if user_request not in (1, 2):
            print("Нет такой операции")
            continue

        return user_request


def bank_account_manager(client):
    chose_operation = choice_operation(2)
    match chose_operation:
        case 1 | 2 | 3:
            bank_account_flow(client, chose_operation)
        case 4:
            primary_bank_account = choice_bank_account(None, client)
            bank_account = choice_bank_account(primary_bank_account['id'], client)
            transition_between_bank_accounts(client, primary_bank_account, bank_account)
        case 0:
            return
        case _:
            print("Нет такой операции")
            return


def bank_account_flow(client,
                      chose_operation=None,
                      input_current_bank_account=None,
                      entity_type: int = 2):
    current_bank_account = input_current_bank_account
    if current_bank_account is None:
        current_bank_account = choice_bank_account(current_bank_account, client)
    if chose_operation is None:
        client_request = choice_operation(entity_type)
    else:
        client_request = chose_operation
    while client_request:
        balance = execute_operation(client_request, current_bank_account)
        save(client, current_bank_account, balance)
        return


def transition_between_bank_accounts(client, primary_bank_account, bank_account):
    user_request = input("Введите сумму для снятия: ")

    while True:
        try:
            user_request = float(user_request)

        except ValueError:
            print("Требуется ввести число")

        if user_request <= 0:
            print("Сумма должна быть положительной")

        if primary_bank_account["balance"] < user_request:
            print("Не хватает средств")

        else:
            break

        user_request = input("Введите сумму для снятия: ")

    primary_balance = request_money(primary_bank_account["balance"], user_request)
    bank_account_balance = put_money(bank_account["balance"], user_request)
    save(client, bank_account, bank_account_balance)
    save(client, primary_bank_account, primary_balance)


def card_manager(client, primary_card, chose_operation):
    match chose_operation:
        case 1 | 2 | 3:
            card_flow(client, primary_card, chose_operation)
        case 4:
            transition_between_card_and_card(client, primary_card)
        case 5:
            transition_between_card_and_bank_account(client, primary_card)
        case 0:
            return
        case _:
            print("Нет такой операции")
            return


def transition_between_card_and_bank_account(client, primary_card):
    primary_bank_account = get_card_bank_account(client, primary_card)
    bank_account = choice_bank_account(primary_bank_account["id"], client)
    user_request = input("Введите сумму для пополнения: ")

    while True:
        try:
            user_request = float(user_request)

        except ValueError:
            print("Требуется ввести число")
        if user_request <= 0:
            print("Сумма должна быть положительной")

        if primary_bank_account["balance"] < user_request:
            print("Не хватает средств")

        else:
            break
        user_request = input("Введите сумму для пополнения: ")

    primary_balance = card_request_money(primary_bank_account['balance'], user_request)
    bank_account_balance = put_money(bank_account["balance"], user_request)
    save(client, bank_account, bank_account_balance)
    save(client, primary_bank_account, primary_balance)


def transition_between_card_and_card(client, primary_card):
    card = choose_card(client, primary_card)
    primary_bank_account = get_card_bank_account(client, primary_card)
    card_bank_account = get_card_bank_account(client, card)
    user_request = input("Введите сумму для пополнения: ")

    while True:
        try:
            user_request = float(user_request)
        except ValueError:
            print("Требуется ввести число")

        if user_request <= 0:
            print("Сумма должна быть положительной")

        if primary_bank_account["balance"] < user_request:
            print("Не хватает средств")

        else:
            break

        user_request = input("Введите сумму для пополнения: ")

    primary_balance = card_request_money(primary_bank_account['balance'], user_request)
    card_balance = card_put_money(card_bank_account['balance'], user_request)
    save(client, primary_bank_account, primary_balance)
    save(client, card_bank_account, card_balance)


def get_card_bank_account(client, card):
    bank_account_id = card["bank_account_id"]
    current_bank_account = None

    for bank_account in client["bank_accounts"]:
        if bank_account["id"] == bank_account_id:
            current_bank_account = bank_account
    return current_bank_account


def card_flow(client, card, chose_operation):
    current_bank_account = get_card_bank_account(client, card)

    bank_account_flow(client, chose_operation, current_bank_account, 1)


def choose_card(client, primary_card):
    cards = card_list(client, primary_card)
    if not cards:
        return None
    while True:
        try:
            card_id = int(input("Выберите порядковый номер карты: "))
            return cards[card_id - 1]
        except ValueError:
            print("Ошбика при вводе порядкового номера")
            continue


def card_list(client: dict[str, Any], primary_card: dict[str, str]) -> list[dict[str, str]]:
    cards = list(filter(lambda item: item != primary_card, client["cards"]))
    if not cards:
        print("Нет доступных карт")
        return []
    print("Список доступных карты: ")
    for index, card in enumerate(cards, 1):
        if primary_card['number'] != card["number"]:
            print(f"{index} - {card['number']}")
    return cards


def card_request_money(amount_money: float, input_amount: float) -> float:
    amount_money -= input_amount
    print(f"Вы сняли со счета: {input_amount:.2f}")
    print(f"Остаток по счету: {amount_money:.2f}")
    return amount_money


def card_put_money(amount_money: float, input_amount: float) -> float:
    amount_money += input_amount
    print(f"Вы пополнили счет на сумму: {input_amount:.2f}")
    print(f"Остаток по счету: {amount_money:.2f}")
    return amount_money


def main() -> None:
    try:
        client: dict[str, Any] = authorize()
        card = request_card_number(client)
    except ValueError as value_error:
        print(str(value_error))
        print("Обратитесь позже")
        return
    except KeyError:
        print("Заведите карту")
        return

    user_request = menu()
    while user_request:
        if user_request == 1:
            chose_operation = choice_operation(user_request)
            card_manager(client, card, chose_operation)
        elif user_request == 2:
            bank_account_manager(client)

        user_request = menu()
    print("Работа завершена!")


if __name__ == '__main__':
    main()
