"""Модуль интерфейса командной строки для конвертера валют."""
import os
import json
from api_client import get_currency_rates
from storage import read_from_file, save_to_file, is_file_fresh, get_all_available_currencies


FAVORITE_CURRENCIES = ["USD", "EUR", "GBP", "RUB"]


def load_currency_data() -> dict:
    """
    Загружает данные о валютах из файла или обновляет их при необходимости.
    
    Returns:
        dict: Данные о валютах
    """
    path = "currency_rate.json"
    
    if not os.path.exists(path) or not is_file_fresh(path, hours=24):
        print("Обновление данных о валютах...")
        all_data = {}
        for currency in FAVORITE_CURRENCIES:
            rates = get_currency_rates(currency)
            if "error" not in rates:
                all_data[currency] = rates
            else:
                print(f"Предупреждение: {rates['error']}")
        if all_data:
            try:
                save_to_file(all_data, path)
                print(f"Данные сохранены в {path}")
            except IOError as e:
                print(f"Ошибка при сохранении: {e}")
        return all_data
    else:
        try:
            return read_from_file(path)
        except (FileNotFoundError, ValueError) as e:
            print(f"Ошибка при чтении файла: {e}")
            return {}


def validate_currency_code(currency_code: str, available_currencies: set) -> tuple:
    """
    Валидирует код валюты.
    
    Args:
        currency_code: Код валюты для проверки
        available_currencies: Множество доступных кодов валют
        
    Returns:
        tuple: (is_valid, error_message)
    """
    if not currency_code:
        return False, "Код валюты не может быть пустым"
    
    currency_code = currency_code.strip().upper()
    
    if currency_code not in available_currencies:
        return False, f"Код валюты '{currency_code}' не найден в списке доступных валют"
    
    return True, ""


def convert_currency(from_currency: str, to_currency: str, amount: float, data: dict) -> tuple:
    """
    Конвертирует сумму из одной валюты в другую.
    
    Args:
        from_currency: Код исходной валюты
        to_currency: Код целевой валюты
        amount: Сумма для конвертации
        data: Данные о валютах
        
    Returns:
        tuple: (success, result_amount, error_message)
    """
    from_currency = from_currency.strip().upper()
    to_currency = to_currency.strip().upper()
    
    if from_currency == to_currency:
        return True, amount, ""
    
    if from_currency not in data:
        return False, None, f"Данные для валюты '{from_currency}' не найдены в файле"
    
    rates_data = data[from_currency]
    
    if "error" in rates_data:
        return False, None, rates_data["error"]
    
    if "result" in rates_data and rates_data.get("result") == "error":
        error_type = rates_data.get("error-type", "unknown")
        return False, None, f"Ошибка API: {error_type}"
    
    if "rates" not in rates_data:
        return False, None, f"Неверный формат данных для валюты '{from_currency}'"
    
    rates = rates_data["rates"]
    
    if to_currency not in rates:
        return False, None, f"Курс для валюты '{to_currency}' не найден в данных для '{from_currency}'"
    
    rate = rates[to_currency]
    result = amount * rate
    
    return True, result, ""


def main():
    """Основная функция интерфейса командной строки."""
    
    print("=" * 50)
    print("Конвертер валют")
    print("=" * 50)
    
    data = load_currency_data()
    
    if not data:
        print("Ошибка: не удалось загрузить данные о валютах")
        return
    
    available_currencies = get_all_available_currencies(data)
    
    if not available_currencies:
        print("Ошибка: нет доступных валют в данных")
        return
    
    print(f"\nДоступно валют: {len(available_currencies)}")
    print(f"Основные валюты: {', '.join(FAVORITE_CURRENCIES)}")
    
    while True:
        print("\n" + "-" * 50)
        print("Введите данные для конвертации:")
        
        from_currency = input("Из валюты (код, например USD): ").strip().upper()
        is_valid, error_msg = validate_currency_code(from_currency, available_currencies)
        if not is_valid:
            print(f"Ошибка: {error_msg}")
            continue
        
        to_currency = input("В валюту (код, например RUB): ").strip().upper()
        is_valid, error_msg = validate_currency_code(to_currency, available_currencies)
        if not is_valid:
            print(f"Ошибка: {error_msg}")
            continue
        
        try:
            amount_str = input("Сумма: ").strip().replace(",", ".")
            amount = float(amount_str)
            if amount < 0:
                print("Ошибка: сумма не может быть отрицательной")
                continue
        except ValueError:
            print("Ошибка: введите корректное число")
            continue
        
        success, result, error_msg = convert_currency(from_currency, to_currency, amount, data)
        
        if success:
            print(f"\nРезультат: {amount:.4f} {from_currency} = {result:.4f} {to_currency}")
        else:
            print(f"Ошибка конвертации: {error_msg}")
        
        continue_choice = input("\nПродолжить? (y/n): ").strip().lower()
        if continue_choice not in ['y', 'yes', 'да', 'д']:
            break
    
    print("\nСпасибо за использование конвертера валют!")


if __name__ == "__main__":
    main()
