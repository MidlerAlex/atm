from main import check_pin_code_condition, get_card_bank_account, deposit, withdraw

# pin code
assert check_pin_code_condition("1234", "1234")

assert not check_pin_code_condition("123", "123")  # Длинна одинаковая, но не удовлетворяет условию pin_code == 4
assert not check_pin_code_condition("abcd", "abcd")
assert not check_pin_code_condition("12345", "12345")
assert not check_pin_code_condition("1234", "5677")

assert deposit(1000, 100) == 1100
assert withdraw(1000, 100) == 900
assert withdraw(1000, 1000) == 0

try:
    withdraw(100, 500)
    assert False, "Снятие больше остатка, должно отказать"
except ValueError:
    pass

print("Все проверки прошли")
