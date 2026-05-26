"""Модуль для работы с файловым хранилищем валютных курсов."""
import json
import os
from datetime import datetime, timedelta


def save_to_file(data: dict, path: str = "currency_rate.json") -> None:
    """
    Сохраняет данные в JSON файл.
    
    Args:
        data: Словарь с данными для сохранения
        path: Путь к файлу
    """
    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)
    except IOError as e:
        raise IOError(f"Ошибка при сохранении файла {path}: {e}")


def read_from_file(path: str = "currency_rate.json") -> dict:
    """
    Читает данные из JSON файла.
    
    Args:
        path: Путь к файлу
        
    Returns:
        dict: Данные из файла
        
    Raises:
        FileNotFoundError: Если файл не найден
        json.JSONDecodeError: Если файл содержит невалидный JSON
    """
    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        raise FileNotFoundError(f"Файл {path} не найден")
    except json.JSONDecodeError as e:
        error_msg = f"Ошибка при чтении JSON из {path}: {e}"
        raise ValueError(error_msg)


def is_file_fresh(path: str, hours: int = 24) -> bool:
    """
    Проверяет, является ли файл свежим (моложе указанного количества часов).
    
    Args:
        path: Путь к файлу
        hours: Количество часов для проверки свежести
        
    Returns:
        bool: True если файл существует и свежий, False иначе
    """
    if not os.path.exists(path):
        return False
    try:
        file_time = datetime.fromtimestamp(os.path.getmtime(path))
        return datetime.now() - file_time < timedelta(hours=hours)
    except OSError:
        return False


def get_all_available_currencies(data: dict) -> set:
    """
    Получает список всех доступных валют из данных.
    
    Args:
        data: Словарь с данными валютных курсов
        
    Returns:
        set: Множество кодов всех доступных валют
    """
    currencies = set()
    for base_currency, rates_data in data.items():
        if isinstance(rates_data, dict) and "rates" in rates_data:
            currencies.add(base_currency)
            currencies.update(rates_data["rates"].keys())
    return currencies
