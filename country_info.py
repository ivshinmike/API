import requests
import json
from colorama import init, Fore, Back, Style

# Инициализация colorama для Windows
init(autoreset=True)


def get_country_info(country: str, max_retries: int = 3) -> dict:
    """
    Получает информацию о стране через API RestCountries
    
    Args:
        country: Название страны
        max_retries: Максимальное количество попыток
        
    Returns:
        dict: Информация о стране или None в случае ошибки
    """
    url = f"https://restcountries.com/v3.1/name/{country}"
    
    for attempt in range(1, max_retries + 1):
        try:
            if attempt > 1:
                print(f"{Fore.YELLOW}Попытка {attempt} из {max_retries}...{Style.RESET_ALL}")
            
            # Увеличиваем таймаут: (connect timeout, read timeout)
            response = requests.get(url, timeout=(10, 30))
            
            if response.status_code == 200:
                data = response.json()
                # API возвращает массив, берем первый элемент
                if data and len(data) > 0:
                    return data[0]
                else:
                    print(f"{Fore.RED}Данные о стране '{country}' не найдены!")
                    return None
            elif response.status_code == 404:
                print(f"{Fore.RED}Страна '{country}' не найдена!")
                return None
            else:
                print(f"{Fore.RED}Ошибка при запросе: статус код {response.status_code}")
                if attempt < max_retries:
                    continue
                return None
                
        except requests.exceptions.Timeout:
            if attempt < max_retries:
                print(f"{Fore.YELLOW}Превышено время ожидания. Повторная попытка...{Style.RESET_ALL}")
                continue
            else:
                print(f"{Fore.RED}Превышено время ожидания запроса после {max_retries} попыток!")
                return None
        except requests.exceptions.ConnectionError as e:
            if attempt < max_retries:
                print(f"{Fore.YELLOW}Ошибка подключения. Повторная попытка...{Style.RESET_ALL}")
                continue
            else:
                print(f"{Fore.RED}Ошибка подключения к серверу: {e}")
                return None
        except requests.exceptions.RequestException as e:
            if attempt < max_retries:
                print(f"{Fore.YELLOW}Ошибка запроса. Повторная попытка...{Style.RESET_ALL}")
                continue
            else:
                print(f"{Fore.RED}Ошибка при выполнении запроса: {e}")
                return None
        except Exception as e:
            print(f"{Fore.RED}Неожиданная ошибка: {e}")
            return None
    
    return None


def format_currency(currencies: dict) -> str:
    """Форматирует информацию о валютах"""
    if not currencies:
        return "Не указано"
    
    currency_list = []
    for code, info in currencies.items():
        name = info.get('name', '')
        symbol = info.get('symbol', '')
        currency_list.append(f"{name} ({code}) {symbol}")
    
    return ", ".join(currency_list)


def format_languages(languages: dict) -> str:
    """Форматирует информацию о языках"""
    if not languages:
        return "Не указано"
    
    return ", ".join(languages.values())


def format_borders(borders: list) -> str:
    """Форматирует информацию о границах"""
    if not borders:
        return "Не указано"
    
    return ", ".join(borders)


def format_timezones(timezones: list) -> str:
    """Форматирует информацию о часовых поясах"""
    if not timezones:
        return "Не указано"
    
    return ", ".join(timezones)


def print_country_info(country_data: dict) -> None:
    """
    Красиво выводит информацию о стране с использованием цветов
    
    Args:
        country_data: Словарь с данными о стране
    """
    if not country_data:
        return
    
    # Основная информация
    name = country_data.get('name', {}).get('common', 'Не указано')
    official_name = country_data.get('name', {}).get('official', 'Не указано')
    capital = ", ".join(country_data.get('capital', ['Не указано']))
    population = country_data.get('population', 0)
    area = country_data.get('area', 0)
    region = country_data.get('region', 'Не указано')
    subregion = country_data.get('subregion', 'Не указано')
    currencies = country_data.get('currencies', {})
    languages = country_data.get('languages', {})
    borders = country_data.get('borders', [])
    timezones = country_data.get('timezones', [])
    flag = country_data.get('flag', '')
    cca2 = country_data.get('cca2', '')
    cca3 = country_data.get('cca3', '')
    
    # Форматирование числовых значений
    population_str = f"{population:,}".replace(",", " ") if population else "Не указано"
    area_str = f"{area:,.2f}".replace(",", " ") if area else "Не указано"
    
    # Вывод с цветами
    print("\n" + "=" * 70)
    print(f"{Fore.CYAN}{Back.BLACK}{Style.BRIGHT}{' ' * 20}ИНФОРМАЦИЯ О СТРАНЕ{' ' * 20}{Style.RESET_ALL}")
    print("=" * 70)
    
    # Флаг и название
    if flag:
        print(f"\n{Fore.YELLOW}{Style.BRIGHT}Флаг:{Style.RESET_ALL} {flag}")
    
    print(f"\n{Fore.GREEN}{Style.BRIGHT}Название:{Style.RESET_ALL}")
    print(f"  {Fore.WHITE}Официальное: {Fore.CYAN}{official_name}{Style.RESET_ALL}")
    print(f"  {Fore.WHITE}Общее: {Fore.CYAN}{name}{Style.RESET_ALL}")
    
    # Коды стран
    if cca2 or cca3:
        print(f"\n{Fore.GREEN}{Style.BRIGHT}Коды:{Style.RESET_ALL}")
        if cca2:
            print(f"  {Fore.WHITE}ISO 3166-1 alpha-2: {Fore.MAGENTA}{cca2}{Style.RESET_ALL}")
        if cca3:
            print(f"  {Fore.WHITE}ISO 3166-1 alpha-3: {Fore.MAGENTA}{cca3}{Style.RESET_ALL}")
    
    # Основная информация
    print(f"\n{Fore.GREEN}{Style.BRIGHT}Основная информация:{Style.RESET_ALL}")
    print(f"  {Fore.WHITE}Столица: {Fore.YELLOW}{capital}{Style.RESET_ALL}")
    print(f"  {Fore.WHITE}Регион: {Fore.YELLOW}{region}{Style.RESET_ALL}")
    if subregion != 'Не указано':
        print(f"  {Fore.WHITE}Подрегион: {Fore.YELLOW}{subregion}{Style.RESET_ALL}")
    print(f"  {Fore.WHITE}Население: {Fore.YELLOW}{population_str} человек{Style.RESET_ALL}")
    print(f"  {Fore.WHITE}Площадь: {Fore.YELLOW}{area_str} км²{Style.RESET_ALL}")
    
    # Валюты
    print(f"\n{Fore.GREEN}{Style.BRIGHT}Валюты:{Style.RESET_ALL}")
    print(f"  {Fore.WHITE}{format_currency(currencies)}{Style.RESET_ALL}")
    
    # Языки
    print(f"\n{Fore.GREEN}{Style.BRIGHT}Языки:{Style.RESET_ALL}")
    print(f"  {Fore.WHITE}{format_languages(languages)}{Style.RESET_ALL}")
    
    # Часовые пояса
    print(f"\n{Fore.GREEN}{Style.BRIGHT}Часовые пояса:{Style.RESET_ALL}")
    print(f"  {Fore.WHITE}{format_timezones(timezones)}{Style.RESET_ALL}")
    
    # Границы
    if borders:
        print(f"\n{Fore.GREEN}{Style.BRIGHT}Граничит с:{Style.RESET_ALL}")
        print(f"  {Fore.WHITE}{format_borders(borders)}{Style.RESET_ALL}")
    
    print("\n" + "=" * 70 + "\n")


def main():
    """
    Главная функция модуля для получения информации о стране
    """
    print(f"{Fore.CYAN}{Style.BRIGHT}{'=' * 70}")
    print(f"{' ' * 15}МОДУЛЬ ПОЛУЧЕНИЯ ИНФОРМАЦИИ О СТРАНЕ")
    print(f"{'=' * 70}{Style.RESET_ALL}\n")
    
    while True:
        country = input(f"{Fore.YELLOW}Введите название страны (или 'exit' для выхода): {Style.RESET_ALL}").strip()
        
        if not country:
            print(f"{Fore.RED}Название страны не может быть пустым!{Style.RESET_ALL}\n")
            continue
        
        if country.lower() == 'exit':
            print(f"{Fore.CYAN}Выход из программы...{Style.RESET_ALL}")
            break
        
        print(f"\n{Fore.CYAN}Загрузка информации о стране '{country}'...{Style.RESET_ALL}")
        country_data = get_country_info(country)
        
        if country_data:
            print_country_info(country_data)
        else:
            print(f"{Fore.RED}Не удалось получить информацию о стране.{Style.RESET_ALL}\n")


if __name__ == "__main__":
    main()
