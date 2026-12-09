from main import check_pin_code_condition, get_card_bank_account

# pin code
assert check_pin_code_condition("1234", "1234")

assert not check_pin_code_condition("123", "123") # Длинна одинаковая, но не удовлетворяет условию pin_code == 4
assert not check_pin_code_condition("abcd", "abcd")
assert not check_pin_code_condition("12345", "12345")
assert not check_pin_code_condition("1234", "5677")



print("Все проверки прошли")