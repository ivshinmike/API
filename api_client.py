"""Модуль для работы с API валютных курсов."""
import requests


def get_currency_rates(base: str) -> dict:
    """
    Получает курсы валют относительно базовой валюты через API.
    
    Args:
        base: Код базовой валюты (например, 'USD')
        
    Returns:
        dict: Данные с курсами валют или словарь с ошибкой
    """
    URL = f"https://open.er-api.com/v6/latest/{base}"
    try:
        response = requests.get(URL, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "result" in data and data["result"] == "error":
                error_type = data.get("error-type", "unknown")
                error_message = f"Ошибка API: {error_type}. Неверный код валюты '{base}' или другая ошибка."
                return {"error": error_message, "status_code": response.status_code}
            return data
        else:
            error_message = f"Не удалось получить курсы валют для базовой валюты {base}. Код ошибки: {response.status_code}"
            return {"error": error_message, "status_code": response.status_code}
    except requests.exceptions.Timeout:
        error_message = f"Превышено время ожидания при запросе к API для валюты {base}"
        return {"error": error_message, "status_code": None}
    except requests.exceptions.ConnectionError:
        error_message = f"Ошибка подключения к API. Проверьте интернет-соединение."
        return {"error": error_message, "status_code": None}
    except requests.exceptions.RequestException as e:
        error_message = f"Ошибка при запросе к API: {e}"
        return {"error": error_message, "status_code": None}
    except Exception as e:
        error_message = f"Неожиданная ошибка: {e}"
        return {"error": error_message, "status_code": None}
