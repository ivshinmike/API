import requests


def get(url, params=None, timeout=10):
    try:
        response = requests.get(url, params=params, timeout=timeout)
    except requests.exceptions.RequestException as e:
        print(f"Ошибка при выполнении запроса: {e}")
        return None

    if response.status_code >= 400:
        print(f"Ошибка при запросе: статус код {response.status_code}")
        return None

    return response
