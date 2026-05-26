import json

from http_client import get


def prompt_json_params() -> dict | None:
    raw = input("Параметры (JSON или Enter для пропуска): ").strip()
    if not raw:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        print("Ошибка: неверный формат JSON для параметров.")
        return "INVALID"


def print_response_body(response) -> None:
    print("Тело ответа:")
    try:
        json_data = response.json()
        print(json.dumps(json_data, indent=2, ensure_ascii=False))
    except json.JSONDecodeError:
        print(response.text)


def make_get_request(url, params=None) -> None:
    print("\n=== GET запрос ===")
    print(f"URL: {url}")
    if params:
        print(f"Параметры: {params}")
    print("-" * 50)

    response = get(url, params=params)
    if response is None:
        return

    print(f"Статус код: {response.status_code}")
    print(f"Заголовки ответа: {dict(response.headers)}")
    print_response_body(response)


def make_get_country_request(country: str) -> None:
    url = f"https://restcountries.com/v3.1/name/{country}"
    make_get_request(url)


def make_get_random_dog_request() -> None:
    url = "https://dog.ceo/api/breeds/image/random"
    response = get(url)
    if response is None:
        return

    try:
        data = response.json()
    except json.JSONDecodeError:
        print("Ошибка: ответ не является валидным JSON.")
        return

    if data.get("status") != "success":
        print("Ошибка: сервис вернул некорректный ответ.")
        return

    image_url = data.get("message")
    if not image_url:
        print("Ошибка: ссылка на изображение отсутствует.")
        return

    print(f"Ссылка на изображение: {image_url}")


def main():
    """
    Главная функция для выбора типа запроса
    """
    print("=" * 50)
    print("Тестовый модуль для API запросов")
    print("=" * 50)

    while True:
        print("\nМеню:")
        print("1 — GET по URL")
        print("2 — Страна")
        print("3 — Случайная собака")
        print("0 — Выход")

        choice = input("\nВаш выбор (0-3): ").strip()

        if choice == "1":
            url = input("Введите URL: ").strip()
            if not url:
                print("URL не может быть пустым!")
                continue

            params = prompt_json_params()
            if params == "INVALID":
                continue

            make_get_request(url, params=params)
        elif choice == "2":
            country = input("Введите название страны: ").strip()
            if not country:
                print("Название страны не может быть пустым!")
                continue
            make_get_country_request(country)
        elif choice == "3":
            make_get_random_dog_request()
        elif choice == "0":
            print("Выход из программы...")
            break
        else:
            print("Неверный выбор! Пожалуйста, выберите 0, 1, 2 или 3.")


if __name__ == "__main__":
    main()
