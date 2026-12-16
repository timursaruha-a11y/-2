"""Console interface."""
import os
from getpass import getpass
from .api import AeroplanesAPI
from .models import Aeroplane
from .services import get_top_by_altitude, filter_by_origin_country
from .storage import JSONSaver


def print_aircraft(aeroplanes):
    if not aeroplanes:
        print("Самолёты не найдены.")
        return
    for index, plane in enumerate(aeroplanes, start=1):
        print(f"{index}. {plane}")


def user_interaction():
    username = os.getenv("OPENSKY_USERNAME")
    password = os.getenv("OPENSKY_PASSWORD")
    if not username:
        username = input("OpenSky username (Enter — анонимный доступ): ").strip() or None
    if username and not password:
        password = getpass("OpenSky password: ")

    api = AeroplanesAPI()
    storage = JSONSaver()

    while True:
        print("\n=== Мониторинг самолётов ===")
        print("1. Получить самолёты над страной")
        print("2. Показать топ N по высоте из сохранённых данных")
        print("3. Найти самолёты по стране регистрации")
        print("4. Показать все сохранённые данные")
        print("0. Выход")
        choice = input("Выберите действие: ").strip()

        try:
            if choice == "1":
                country = input("Введите страну (например, Spain): ").strip()
                if not country:
                    print("Название страны обязательно.")
                    continue
                # Use optional credentials if configured in environment.
                from .api import NominatimAPI, OpenSkyAPI
                api = AeroplanesAPI(
                    NominatimAPI(),
                    OpenSkyAPI(username=username, password=password),
                )
                states = api.get_aeroplanes(country)
                planes = Aeroplane.cast_to_object_list(states)
                storage_count = len(planes)
                from .services import save_all
                save_all(storage, planes)
                print(f"Получено и сохранено записей: {storage_count}")
                print_aircraft(planes[:20])
            elif choice == "2":
                count = int(input("Сколько самолётов показать? "))
                print_aircraft(get_top_by_altitude(storage.get_aeroplanes(), count))
            elif choice == "3":
                country = input("Страна регистрации (например, United States): ")
                print_aircraft(filter_by_origin_country(storage.get_aeroplanes(), country))
            elif choice == "4":
                print_aircraft(storage.get_aeroplanes())
            elif choice == "0":
                print("До свидания!")
                break
            else:
                print("Неизвестная команда.")
        except (ValueError, TypeError) as error:
            print(f"Ошибка ввода или данных: {error}")
        except Exception as error:
            print(f"Ошибка при обращении к сервису: {error}")


if __name__ == "__main__":
    user_interaction()
