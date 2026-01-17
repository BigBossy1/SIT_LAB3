import csv
import os
import sys
from pathlib import Path

# Добавляем путь проекта в PYTHONPATH
sys.path.append(str(Path(__file__).resolve().parent))

# Настройка Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'education_project.settings')
import django

django.setup()

from education_data.models import Country, EducationRecord


def import_from_csv(csv_file_path):
    """Импорт данных из CSV файла в базу данных"""

    print(f"Начинаем импорт данных из файла: {csv_file_path}")

    # Счетчики
    countries_created = 0
    records_created = 0
    countries_exist = 0
    records_exist = 0

    # Словарь для кэширования стран
    countries_cache = {}

    try:
        with open(csv_file_path, 'r', encoding='utf-8') as file:
            csv_reader = csv.DictReader(file)

            for i, row in enumerate(csv_reader, 1):
                try:
                    # Получаем данные из строки
                    entity = row['Entity'].strip()
                    code = row['Code'].strip() if row['Code'].strip() != '' else None
                    year = int(row['Year'])

                    # Обработка числовых значений (могут быть пустыми или с ошибками)
                    no_edu_str = row['Share of population with no formal education, 1820-2020'].strip()
                    some_edu_str = row['Share of population with some formal education, 1820-2020'].strip()

                    no_education = float(no_edu_str) if no_edu_str else None
                    some_education = float(some_edu_str) if some_edu_str else None

                    # Проверяем данные
                    if no_education is not None and (no_education < 0 or no_education > 100):
                        print(f"Внимание: некорректное значение no_education для {entity}, {year}: {no_education}")
                        no_education = None

                    if some_education is not None and (some_education < 0 or some_education > 100):
                        print(f"Внимание: некорректное значение some_education для {entity}, {year}: {some_education}")
                        some_education = None

                    # Создаем или получаем страну
                    country_key = (entity, code)

                    if country_key in countries_cache:
                        country = countries_cache[country_key]
                    else:
                        # Пытаемся найти страну по коду или имени
                        if code:
                            country, created = Country.objects.get_or_create(
                                code=code,
                                defaults={'name': entity}
                            )
                        else:
                            country, created = Country.objects.get_or_create(
                                name=entity,
                                defaults={'code': code}
                            )

                        if created:
                            countries_created += 1
                        else:
                            countries_exist += 1

                        countries_cache[country_key] = country

                    # Создаем или обновляем запись об образовании
                    record, created = EducationRecord.objects.get_or_create(
                        country=country,
                        year=year,
                        defaults={
                            'no_education': no_education,
                            'some_education': some_education
                        }
                    )

                    if created:
                        records_created += 1
                    else:
                        # Обновляем существующую запись
                        if record.no_education != no_education or record.some_education != some_education:
                            record.no_education = no_education
                            record.some_education = some_education
                            record.save()
                        records_exist += 1

                    # Выводим прогресс
                    if i % 100 == 0:
                        print(f"Обработано {i} записей...")

                except Exception as e:
                    print(
                        f"Ошибка при обработке строки {i} ({row.get('Entity', 'N/A')}, {row.get('Year', 'N/A')}): {e}")
                    continue

        print("\n" + "=" * 50)
        print("ИМПОРТ ЗАВЕРШЕН УСПЕШНО")
        print("=" * 50)
        print(f"Создано стран: {countries_created}")
        print(f"Уже существовало стран: {countries_exist}")
        print(f"Создано записей об образовании: {records_created}")
        print(f"Уже существовало записей: {records_exist}")
        print(f"Всего в кэше стран: {len(countries_cache)}")

        # Выводим общую статистику
        print("\nОБЩАЯ СТАТИСТИКА БАЗЫ ДАННЫХ:")
        print(f"Всего стран в БД: {Country.objects.count()}")
        print(f"Всего записей об образовании в БД: {EducationRecord.objects.count()}")

    except FileNotFoundError:
        print(f"Файл не найден: {csv_file_path}")
    except Exception as e:
        print(f"Критическая ошибка: {e}")


if __name__ == "__main__":
    # Укажите путь к вашему CSV файлу
    csv_file = "1- share-of-the-world-population-with-at-least-basic-education.csv"

    # Проверяем существование файла
    if not os.path.exists(csv_file):
        print(f"CSV файл не найден: {csv_file}")
        print("Поместите файл в ту же директорию, что и этот скрипт.")
        print("Или укажите полный путь к файлу.")
        csv_file = input("Введите путь к CSV файлу: ")

    # Запускаем импорт
    import_from_csv(csv_file)