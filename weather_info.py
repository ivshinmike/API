import requests
import json
from colorama import init, Fore, Back, Style

# Инициализация colorama для Windows
init(autoreset=True)


def get_weather_data(url: str, params: dict = None, headers: dict = None, max_retries: int = 3) -> dict:
    """
    Получает данные о погоде в формате JSON
    
    Args:
        url: URL для запроса
        params: Параметры запроса (dict)
        headers: Заголовки запроса (dict)
        max_retries: Максимальное количество попыток
        
    Returns:
        dict: JSON данные или None в случае ошибки
    """
    for attempt in range(1, max_retries + 1):
        try:
            if attempt > 1:
                print(f"{Fore.YELLOW}Попытка {attempt} из {max_retries}...{Style.RESET_ALL}")
            
            # Увеличиваем таймаут: (connect timeout, read timeout)
            response = requests.get(url, params=params, headers=headers, timeout=(10, 30))
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    return data
                except json.JSONDecodeError:
                    print(f"{Fore.RED}Ошибка: ответ не является валидным JSON!")
                    return None
            elif response.status_code == 401:
                # Ошибка авторизации - не нужно повторять попытки
                print(f"{Fore.RED}Ошибка авторизации (401 Unauthorized)!{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}Возможные причины:{Style.RESET_ALL}")
                print(f"{Fore.WHITE}  - Неверный или отсутствующий API ключ{Style.RESET_ALL}")
                print(f"{Fore.WHITE}  - Неверные учетные данные{Style.RESET_ALL}")
                print(f"{Fore.WHITE}  - API ключ истек или неактивен{Style.RESET_ALL}")
                try:
                    error_data = response.json()
                    if 'message' in error_data:
                        print(f"{Fore.YELLOW}Сообщение от API: {error_data['message']}{Style.RESET_ALL}")
                except:
                    pass
                return None
            elif response.status_code == 403:
                print(f"{Fore.RED}Доступ запрещен (403 Forbidden)!{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}Возможно, у вас нет прав для доступа к этому ресурсу.{Style.RESET_ALL}")
                return None
            elif response.status_code == 404:
                print(f"{Fore.RED}Данные не найдены (404 Not Found)!{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}Проверьте правильность URL или параметров запроса.{Style.RESET_ALL}")
                return None
            elif response.status_code == 429:
                # Слишком много запросов
                if attempt < max_retries:
                    wait_time = attempt * 2
                    print(f"{Fore.YELLOW}Слишком много запросов (429). Ожидание {wait_time} секунд...{Style.RESET_ALL}")
                    import time
                    time.sleep(wait_time)
                    continue
                else:
                    print(f"{Fore.RED}Слишком много запросов (429). Попробуйте позже.{Style.RESET_ALL}")
                    return None
            elif response.status_code >= 500:
                # Ошибки сервера - стоит повторить
                print(f"{Fore.RED}Ошибка сервера: статус код {response.status_code}{Style.RESET_ALL}")
                if attempt < max_retries:
                    print(f"{Fore.YELLOW}Повторная попытка...{Style.RESET_ALL}")
                    continue
                return None
            else:
                print(f"{Fore.RED}Ошибка при запросе: статус код {response.status_code}{Style.RESET_ALL}")
                try:
                    error_data = response.json()
                    if 'message' in error_data or 'error' in error_data:
                        error_msg = error_data.get('message') or error_data.get('error')
                        print(f"{Fore.YELLOW}Сообщение: {error_msg}{Style.RESET_ALL}")
                except:
                    pass
                # Для других ошибок не повторяем попытки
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


def extract_key_fields(data: dict) -> dict:
    """
    Извлекает ключевые поля из JSON ответа
    
    Args:
        data: JSON данные
        
    Returns:
        dict: Словарь с ключевыми полями
    """
    key_fields = {}
    
    # Попытка извлечь температуру (разные варианты структуры API)
    # Вариант 1: main.temp или main_temp
    if 'main' in data:
        main_data = data.get('main', {})
        if 'temp' in main_data:
            key_fields['temperature'] = main_data.get('temp')
        if 'feels_like' in main_data:
            key_fields['feels_like'] = main_data.get('feels_like')
        if 'humidity' in main_data:
            key_fields['humidity'] = main_data.get('humidity')
        if 'pressure' in main_data:
            key_fields['pressure'] = main_data.get('pressure')
    
    # Вариант 2: main_temp напрямую
    if 'main_temp' in data:
        key_fields['temperature'] = data.get('main_temp')
    
    # Попытка извлечь описание погоды
    if 'weather' in data and isinstance(data.get('weather'), list) and len(data.get('weather', [])) > 0:
        weather_desc = data.get('weather')[0]
        if 'description' in weather_desc:
            key_fields['description'] = weather_desc.get('description')
        if 'main' in weather_desc:
            key_fields['weather_main'] = weather_desc.get('main')
    
    # Попытка извлечь название города/места
    if 'name' in data:
        key_fields['location'] = data.get('name')
    elif 'city' in data:
        city_data = data.get('city', {})
        if isinstance(city_data, dict) and 'name' in city_data:
            key_fields['location'] = city_data.get('name')
        elif isinstance(city_data, str):
            key_fields['location'] = city_data
    
    # Попытка извлечь скорость ветра
    if 'wind' in data:
        wind_data = data.get('wind', {})
        if 'speed' in wind_data:
            key_fields['wind_speed'] = wind_data.get('speed')
    
    return key_fields


def format_temperature(temp: float, unit: str = "°C") -> str:
    """Форматирует температуру"""
    if temp is None:
        return "Не указано"
    return f"{temp:.1f}{unit}"


def format_pressure(pressure: float) -> str:
    """Форматирует давление"""
    if pressure is None:
        return "Не указано"
    return f"{pressure:.0f} гПа"


def format_humidity(humidity: float) -> str:
    """Форматирует влажность"""
    if humidity is None:
        return "Не указано"
    return f"{humidity:.0f}%"


def format_wind_speed(speed: float) -> str:
    """Форматирует скорость ветра"""
    if speed is None:
        return "Не указано"
    return f"{speed:.1f} м/с"


def print_weather_info(data: dict) -> None:
    """
    Красиво выводит ключевые поля из JSON ответа с использованием цветов
    
    Args:
        data: Словарь с JSON данными
    """
    if not data:
        return
    
    # Извлекаем ключевые поля
    key_fields = extract_key_fields(data)
    
    if not key_fields:
        print(f"{Fore.RED}Не удалось извлечь ключевые поля из ответа.{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Полный JSON ответ:{Style.RESET_ALL}")
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return
    
    # Вывод с цветами
    print("\n" + "=" * 70)
    print(f"{Fore.CYAN}{Back.BLACK}{Style.BRIGHT}{' ' * 20}ИНФОРМАЦИЯ О ПОГОДЕ{' ' * 20}{Style.RESET_ALL}")
    print("=" * 70)
    
    # Местоположение
    if 'location' in key_fields:
        print(f"\n{Fore.GREEN}{Style.BRIGHT}Местоположение:{Style.RESET_ALL}")
        print(f"  {Fore.CYAN}{key_fields['location']}{Style.RESET_ALL}")
    
    # Температура (главное поле)
    if 'temperature' in key_fields:
        temp = key_fields['temperature']
        # Определяем цвет в зависимости от температуры
        if temp is not None:
            if temp < 0:
                temp_color = Fore.BLUE
            elif temp < 15:
                temp_color = Fore.CYAN
            elif temp < 25:
                temp_color = Fore.GREEN
            elif temp < 30:
                temp_color = Fore.YELLOW
            else:
                temp_color = Fore.RED
        else:
            temp_color = Fore.WHITE
        
        print(f"\n{Fore.GREEN}{Style.BRIGHT}Температура:{Style.RESET_ALL}")
        print(f"  {Fore.WHITE}Текущая: {temp_color}{format_temperature(temp)}{Style.RESET_ALL}")
        
        if 'feels_like' in key_fields:
            feels_like = key_fields['feels_like']
            print(f"  {Fore.WHITE}Ощущается как: {temp_color}{format_temperature(feels_like)}{Style.RESET_ALL}")
    
    # Описание погоды
    if 'description' in key_fields or 'weather_main' in key_fields:
        print(f"\n{Fore.GREEN}{Style.BRIGHT}Погодные условия:{Style.RESET_ALL}")
        if 'weather_main' in key_fields:
            print(f"  {Fore.WHITE}Основное: {Fore.YELLOW}{key_fields['weather_main']}{Style.RESET_ALL}")
        if 'description' in key_fields:
            print(f"  {Fore.WHITE}Описание: {Fore.YELLOW}{key_fields['description'].title()}{Style.RESET_ALL}")
    
    # Влажность
    if 'humidity' in key_fields:
        print(f"\n{Fore.GREEN}{Style.BRIGHT}Влажность:{Style.RESET_ALL}")
        print(f"  {Fore.WHITE}{format_humidity(key_fields['humidity'])}{Style.RESET_ALL}")
    
    # Давление
    if 'pressure' in key_fields:
        print(f"\n{Fore.GREEN}{Style.BRIGHT}Давление:{Style.RESET_ALL}")
        print(f"  {Fore.WHITE}{format_pressure(key_fields['pressure'])}{Style.RESET_ALL}")
    
    # Скорость ветра
    if 'wind_speed' in key_fields:
        print(f"\n{Fore.GREEN}{Style.BRIGHT}Ветер:{Style.RESET_ALL}")
        print(f"  {Fore.WHITE}Скорость: {Fore.CYAN}{format_wind_speed(key_fields['wind_speed'])}{Style.RESET_ALL}")
    
    print("\n" + "=" * 70 + "\n")


def main():
    """
    Главная функция модуля для получения информации о погоде
    """
    print(f"{Fore.CYAN}{Style.BRIGHT}{'=' * 70}")
    print(f"{' ' * 15}МОДУЛЬ ПОЛУЧЕНИЯ ИНФОРМАЦИИ О ПОГОДЕ")
    print(f"{'=' * 70}{Style.RESET_ALL}\n")
    
    while True:
        print(f"{Fore.YELLOW}Выберите способ ввода:{Style.RESET_ALL}")
        print("1. Ввести URL напрямую")
        print("2. Использовать OpenWeatherMap API (требуется API ключ)")
        print("3. Выход")
        
        choice = input(f"\n{Fore.YELLOW}Ваш выбор (1-3): {Style.RESET_ALL}").strip()
        
        if choice == "1":
            url = input(f"{Fore.YELLOW}Введите URL: {Style.RESET_ALL}").strip()
            if not url:
                print(f"{Fore.RED}URL не может быть пустым!{Style.RESET_ALL}\n")
                continue
            
            # Опциональные параметры
            print(f"\n{Fore.CYAN}Подсказка: JSON формат - это словарь в фигурных скобках.{Style.RESET_ALL}")
            print(f"{Fore.CYAN}Примеры для OpenWeatherMap API (Москва):{Style.RESET_ALL}")
            print(f"{Fore.WHITE}  URL: https://api.openweathermap.org/data/2.5/weather{Style.RESET_ALL}")
            print(f"{Fore.WHITE}  Параметры: {{\"q\": \"Moscow,RU\", \"appid\": \"ваш_api_ключ\", \"units\": \"metric\", \"lang\": \"ru\"}}{Style.RESET_ALL}")
            print(f"{Fore.WHITE}  Заголовки: (обычно не требуются, можно оставить пустым){Style.RESET_ALL}")
            print(f"{Fore.CYAN}Или для запроса по координатам:{Style.RESET_ALL}")
            print(f"{Fore.WHITE}  Параметры: {{\"lat\": 55.7558, \"lon\": 37.6173, \"appid\": \"ваш_api_ключ\", \"units\": \"metric\", \"lang\": \"ru\"}}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Примечание: Для OpenWeatherMap нужен API ключ (бесплатный на openweathermap.org){Style.RESET_ALL}")
            print(f"{Fore.CYAN}Если параметры не нужны, просто нажмите Enter.{Style.RESET_ALL}\n")
            
            params_input = input(f"{Fore.YELLOW}Параметры запроса (JSON формат, или Enter для пропуска): {Style.RESET_ALL}").strip()
            headers_input = input(f"{Fore.YELLOW}Заголовки (JSON формат, или Enter для пропуска): {Style.RESET_ALL}").strip()
            
            params = None
            headers = None
            
            if params_input:
                try:
                    params = json.loads(params_input)
                except json.JSONDecodeError as e:
                    print(f"{Fore.RED}Ошибка: неверный формат JSON для параметров!{Style.RESET_ALL}")
                    print(f"{Fore.RED}Детали: {e}{Style.RESET_ALL}")
                    print(f"{Fore.YELLOW}Правильный формат: {{\"ключ\": \"значение\"}} или {{\"ключ\": число}}{Style.RESET_ALL}\n")
                    continue
            
            if headers_input:
                try:
                    headers = json.loads(headers_input)
                except json.JSONDecodeError as e:
                    print(f"{Fore.RED}Ошибка: неверный формат JSON для заголовков!{Style.RESET_ALL}")
                    print(f"{Fore.RED}Детали: {e}{Style.RESET_ALL}")
                    print(f"{Fore.YELLOW}Правильный формат: {{\"Content-Type\": \"application/json\"}}{Style.RESET_ALL}\n")
                    continue
            
            print(f"\n{Fore.CYAN}Загрузка данных...{Style.RESET_ALL}")
            data = get_weather_data(url, params=params, headers=headers)
            
            if data:
                print_weather_info(data)
            else:
                print(f"{Fore.RED}Не удалось получить данные.{Style.RESET_ALL}\n")
        
        elif choice == "2":
            city = input(f"{Fore.YELLOW}Введите название города: {Style.RESET_ALL}").strip()
            if not city:
                print(f"{Fore.RED}Название города не может быть пустым!{Style.RESET_ALL}\n")
                continue
            
            api_key = input(f"{Fore.YELLOW}Введите API ключ OpenWeatherMap: {Style.RESET_ALL}").strip()
            if not api_key:
                print(f"{Fore.RED}API ключ не может быть пустым!{Style.RESET_ALL}\n")
                continue
            
            url = "https://api.openweathermap.org/data/2.5/weather"
            params = {
                'q': city,
                'appid': api_key,
                'units': 'metric',  # Для получения температуры в Цельсиях
                'lang': 'ru'  # Русский язык для описаний
            }
            
            print(f"\n{Fore.CYAN}Загрузка данных о погоде в городе '{city}'...{Style.RESET_ALL}")
            data = get_weather_data(url, params=params)
            
            if data:
                print_weather_info(data)
            else:
                print(f"{Fore.RED}Не удалось получить данные о погоде.{Style.RESET_ALL}\n")
        
        elif choice == "3":
            print(f"{Fore.CYAN}Выход из программы...{Style.RESET_ALL}")
            break
        
        else:
            print(f"{Fore.RED}Неверный выбор! Пожалуйста, выберите 1, 2 или 3.{Style.RESET_ALL}\n")


if __name__ == "__main__":
    main()
