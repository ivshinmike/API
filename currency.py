"""Скрипт для инициализации и обновления данных о валютах."""
from api_client import get_currency_rates
from storage import save_to_file, read_from_file, is_file_fresh


FAVORITE_CURRENCIES = ["USD", "EUR", "GBP", "RUB"]


def update_currency_rates():
    """Обновляет данные о валютах и сохраняет в currency_rate.json"""
    all_data = {}
    for currency in FAVORITE_CURRENCIES:
        print(f"Получение данных для {currency}...")
        rates = get_currency_rates(currency)
        if "error" not in rates:
            all_data[currency] = rates
        else:
            print(f"Предупреждение: {rates['error']}")
    
    if all_data:
        try:
            save_to_file(all_data, "currency_rate.json")
            print(f"Данные обновлены в currency_rate.json")
        except IOError as e:
            print(f"Ошибка при сохранении: {e}")
    else:
        print("Ошибка: не удалось получить данные ни для одной валюты")


if __name__ == "__main__":
    update_currency_rates()