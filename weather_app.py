"""Модуль для получения погоды через OpenWeather API."""
import os
import json
import time
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Загрузка переменных окружения из .env
load_dotenv()
API_KEY = os.getenv("API_KEY")

GEOCODING_URL = "http://api.openweathermap.org/geo/1.0/direct"
WEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
CACHE_FILE = "weather_cache.json"
CACHE_VALIDITY_HOURS = 3
MAX_RETRIES = 3


def save_to_cache(weather_data: dict, city: str = None, lat: float = None, lon: float = None):
    """
    Сохраняет данные о погоде в кэш.
    
    Args:
        weather_data: Данные о погоде
        city: Название города (опционально)
        lat: Широта (опционально)
        lon: Долгота (опционально)
    """
    cache_data = {
        "weather": weather_data,
        "city": city,
        "lat": lat,
        "lon": lon,
        "fetched_at": datetime.now().isoformat()
    }
    try:
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(cache_data, f, ensure_ascii=False, indent=2)
    except IOError:
        pass  # Игнорируем ошибки записи кэша


def load_from_cache() -> dict:
    """
    Загружает данные из кэша.
    
    Returns:
        dict: Данные кэша или None, если кэш не существует или невалиден
    """
    try:
        if not os.path.exists(CACHE_FILE):
            return None
        
        with open(CACHE_FILE, "r", encoding="utf-8") as f:
            cache_data = json.load(f)
        
        # Проверяем актуальность кэша
        fetched_at = datetime.fromisoformat(cache_data.get("fetched_at", ""))
        age = datetime.now() - fetched_at
        
        if age < timedelta(hours=CACHE_VALIDITY_HOURS):
            return cache_data
        else:
            return None
    except (IOError, json.JSONDecodeError, ValueError, KeyError):
        return None


def retry_with_backoff(func, *args, **kwargs):
    """
    Выполняет функцию с ретраями и экспоненциальной паузой.
    
    Args:
        func: Функция для выполнения
        *args: Позиционные аргументы функции
        **kwargs: Именованные аргументы функции
        
    Returns:
        Результат выполнения функции
        
    Raises:
        ValueError: Если все попытки исчерпаны
    """
    last_exception = None
    
    for attempt in range(MAX_RETRIES):
        try:
            return func(*args, **kwargs)
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
            last_exception = e
            if attempt < MAX_RETRIES - 1:
                wait_time = 2 ** attempt  # 1s, 2s, 4s
                print(f"⚠️  Сетевая ошибка. Повтор через {wait_time} сек... (попытка {attempt + 1}/{MAX_RETRIES})")
                time.sleep(wait_time)
            else:
                raise ValueError(f"Не удалось выполнить запрос после {MAX_RETRIES} попыток: {e}")
        except ValueError as e:
            # Проверяем, является ли это ошибкой 429 (Too Many Requests)
            error_str = str(e)
            if "429" in error_str or "Too Many Requests" in error_str or "превышен лимит" in error_str.lower():
                last_exception = e
                if attempt < MAX_RETRIES - 1:
                    wait_time = 2 ** attempt
                    print(f"⚠️  Превышен лимит запросов. Ожидание {wait_time} сек... (попытка {attempt + 1}/{MAX_RETRIES})")
                    time.sleep(wait_time)
                else:
                    raise ValueError(f"Превышен лимит запросов после {MAX_RETRIES} попыток. Попробуйте позже.")
            else:
                raise  # Другие ValueError не требуют ретраев
    
    if last_exception:
        raise ValueError(str(last_exception))


def _get_coordinates_internal(city: str) -> tuple[float, float]:
    """
    Внутренняя функция для получения координат города.
    
    Args:
        city: Название города
        
    Returns:
        tuple[float, float]: Кортеж (широта, долгота)
        
    Raises:
        ValueError: Если город не найден или произошла ошибка API
    """
    if not API_KEY:
        raise ValueError("API_KEY не установлен. Проверьте файл .env")
    
    params = {
        "q": city,
        "limit": 5,
        "lang": "ru",
        "appid": API_KEY
    }
    
    response = requests.get(GEOCODING_URL, params=params, timeout=10)
    
    if response.status_code != 200:
        if response.status_code == 401:
            raise ValueError("Неверный API ключ. Проверьте API_KEY в файле .env")
        if response.status_code == 429:
            raise ValueError("Ошибка 429: Превышен лимит запросов")
        raise ValueError(f"Ошибка API геокодинга. Код: {response.status_code}")
    
    data = response.json()
    
    if not data or len(data) == 0:
        raise ValueError(f"Город '{city}' не найден")
    
    lat = data[0].get("lat")
    lon = data[0].get("lon")
    
    if lat is None or lon is None:
        raise ValueError(f"Не удалось получить координаты для города '{city}'")
    
    return (lat, lon)


def get_coordinates(city: str) -> tuple[float, float]:
    """
    Получает координаты города через OpenWeather Geocoding API с ретраями.
    
    Args:
        city: Название города
        
    Returns:
        tuple[float, float]: Кортеж (широта, долгота)
        
    Raises:
        ValueError: Если город не найден или произошла ошибка API
    """
    return retry_with_backoff(_get_coordinates_internal, city)


def _get_weather_by_coordinates_internal(latitude: float, longitude: float) -> dict:
    """
    Внутренняя функция для получения погоды по координатам.
    
    Args:
        latitude: Широта
        longitude: Долгота
        
    Returns:
        dict: Данные о погоде
        
    Raises:
        ValueError: Если произошла ошибка API
    """
    if not API_KEY:
        raise ValueError("API_KEY не установлен. Проверьте файл .env")
    
    params = {
        "lat": latitude,
        "lon": longitude,
        "units": "metric",
        "lang": "ru",
        "appid": API_KEY
    }
    
    response = requests.get(WEATHER_URL, params=params, timeout=10)
    
    if response.status_code != 200:
        if response.status_code == 401:
            raise ValueError("Неверный API ключ. Проверьте API_KEY в файле .env")
        if response.status_code == 429:
            raise ValueError("Ошибка 429: Превышен лимит запросов")
        raise ValueError(f"Ошибка API погоды. Код: {response.status_code}")
    
    data = response.json()
    
    if "cod" in data and data["cod"] != 200:
        error_message = data.get("message", "Неизвестная ошибка")
        raise ValueError(f"Ошибка API: {error_message}")
    
    return data


def get_weather_by_coordinates(latitude: float, longitude: float, city: str = None, use_cache: bool = True) -> dict:
    """
    Получает текущую погоду по координатам через OpenWeather Current Weather API.
    Поддерживает кэширование и ретраи.
    
    Args:
        latitude: Широта
        longitude: Долгота
        city: Название города (для кэша, опционально)
        use_cache: Использовать ли кэш при сетевых ошибках
        
    Returns:
        dict: Данные о погоде
        
    Raises:
        ValueError: Если произошла ошибка API
    """
    try:
        weather_data = retry_with_backoff(_get_weather_by_coordinates_internal, latitude, longitude)
        # Сохраняем успешный ответ в кэш
        save_to_cache(weather_data, city=city, lat=latitude, lon=longitude)
        return weather_data
    except ValueError as e:
        error_str = str(e)
        # Проверяем, является ли это сетевой ошибкой
        is_network_error = any(keyword in error_str.lower() for keyword in [
            "подключения", "connection", "timeout", "ожидания", "превышен лимит"
        ])
        
        if use_cache and is_network_error:
            # Пытаемся загрузить из кэша
            cache_data = load_from_cache()
            if cache_data:
                print(f"⚠️  Сетевая ошибка. Используем данные из кэша (обновлены {cache_data.get('fetched_at', 'неизвестно')})")
                return cache_data.get("weather")
        
        raise


def get_weather_by_city(city: str, use_cache: bool = True) -> dict:
    """
    Получает текущую погоду по названию города.
    Поддерживает кэширование и ретраи.
    
    Args:
        city: Название города
        use_cache: Использовать ли кэш при сетевых ошибках
        
    Returns:
        dict: Данные о погоде
        
    Raises:
        ValueError: Если произошла ошибка при получении координат или погоды
    """
    try:
        lat, lon = get_coordinates(city)
        return get_weather_by_coordinates(lat, lon, city=city, use_cache=use_cache)
    except ValueError as e:
        raise ValueError(str(e))


def display_weather(weather_data: dict, location: str = None):
    """
    Выводит информацию о погоде.
    
    Args:
        weather_data: Данные о погоде
        location: Название локации (опционально)
    """
    if location:
        print(f"\n🌤️  Погода в {location}:")
    else:
        city_name = weather_data.get('name', 'Неизвестно')
        print(f"\n🌤️  Погода в {city_name}:")
    
    main_data = weather_data.get('main', {})
    weather_desc = weather_data.get('weather', [{}])[0]
    
    print(f"  Температура: {main_data.get('temp', 'N/A')}°C")
    print(f"  Ощущается как: {main_data.get('feels_like', 'N/A')}°C")
    print(f"  Описание: {weather_desc.get('description', 'N/A')}")
    print(f"  Влажность: {main_data.get('humidity', 'N/A')}%")
    print(f"  Давление: {main_data.get('pressure', 'N/A')} гПа")
    
    wind = weather_data.get('wind', {})
    if wind:
        print(f"  Ветер: {wind.get('speed', 'N/A')} м/с")
    
    print()


def main():
    """Основная функция с интерактивным меню."""
    import sys
    
    # Если передан аргумент командной строки, используем старый режим
    if len(sys.argv) > 1:
        city = sys.argv[1]
        print(f"Получаем погоду для города: {city}")
        try:
            weather_data = get_weather_by_city(city)
            display_weather(weather_data, city)
        except ValueError as e:
            print(f"Ошибка: {e}")
        return
    
    # Интерактивный режим
    print("=" * 50)
    print("🌤️  Приложение для получения погоды")
    print("=" * 50)
    
    while True:
        print("\nРежимы ввода:")
        print("  1 — по городу")
        print("  2 — по координатам")
        print("  0 — выход")
        
        choice = input("\nВыберите режим: ").strip()
        
        if choice == "0":
            print("До свидания!")
            break
        elif choice == "1":
            city = input("Введите название города: ").strip()
            if not city:
                print("❌ Название города не может быть пустым")
                continue
            
            print(f"\nПолучаем погоду для города: {city}")
            try:
                weather_data = get_weather_by_city(city)
                display_weather(weather_data, city)
            except ValueError as e:
                print(f"❌ Ошибка: {e}")
        
        elif choice == "2":
            try:
                lat_str = input("Введите широту: ").strip()
                lon_str = input("Введите долготу: ").strip()
                
                latitude = float(lat_str)
                longitude = float(lon_str)
                
                print(f"\nПолучаем погоду для координат: {latitude}, {longitude}")
                try:
                    weather_data = get_weather_by_coordinates(latitude, longitude)
                    display_weather(weather_data)
                except ValueError as e:
                    print(f"❌ Ошибка: {e}")
            except ValueError:
                print("❌ Неверный формат координат. Используйте числа (например: 55.7558)")
        
        else:
            print("❌ Неверный выбор. Попробуйте снова.")


if __name__ == "__main__":
    main()
