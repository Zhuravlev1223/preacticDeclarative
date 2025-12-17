# Библиотечная система управления (Library Management System)

Декларативная система управления библиотекой, разработанная с использованием Django и принципов декларативного программирования.

##  Описание 

Система управления библиотекой, демонстрирующая принципы декларативного программирования в Django:

- **Декларативные модели** с бизнес-правилами на уровне базы данных
- **Сложные ORM запросы** без использования raw SQL
- **Функциональное программирование** с чистыми функциями
- **DRF сериализаторы** с декларативной валидацией
- **Кастомные менеджеры** для переиспользуемых запросов

## Технологии

- Django 5.2.9
- Django REST Framework
- SQLite (по умолчанию)
- pytest для тестирования

## Требования

- Python 3.8+
- pip

##  Установка и запуск

### 1. Клонирование репозитория

```bash
git clone <URL_репозитория>
cd Dicklarativ
```

### 2. Создание виртуального окружения

```bash
# Создание виртуального окружения
python3 -m venv venv

# Активация окружения
# На Linux/Mac:
source venv/bin/activate
# На Windows:
venv\Scripts\activate
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 4. Применение миграций

```bash
python manage.py migrate
```

### 5. Создание тестовых данных

```bash
python manage.py populate_data
```

Эта команда создаст:
- 3 авторов
- 10 книг разных жанров
- 5 читателей
- Несколько записей о выдаче книг

### 6. Создание суперпользователя (опционально)

```bash
python manage.py createsuperuser
```

### 7. Запуск сервера

```bash
python manage.py runserver
```

Приложение будет доступно по адресу: http://127.0.0.1:8000

##  Тестирование

Запуск всех тестов:

```bash
python -m pytest library/tests.py -v
```

Запуск конкретного теста:

```bash
python -m pytest library/tests.py::DeclarativeQueriesTestCase::test_books_after_2010_with_many_pages -v
```

##  API Endpoints

### Основные endpoints:

- **GET** `/api/books/` - Список всех книг
- **GET** `/api/books/{id}/` - Детали конкретной книги
- **POST** `/api/bookloans/` - Выдать книгу читателю
- **PATCH** `/api/bookloans/{id}/` - Вернуть книгу (обновить return_date)
- **GET** `/api/readers/` - Список читателей
- **GET** `/api/authors/` - Список авторов

### Административная панель:

- **URL**: `/admin/` - для управления всеми данными через веб-интерфейс

## Декларативные функции

### Модели (library/models.py)

Система включает 4 основные модели:

1. **Author** - авторы книг
   - Уникальные имена
   - Индексированные поля для быстрого поиска

2. **Book** - книги библиотеки
   - Уникальные ISBN
   - Валидация количества страниц
   - Связи с автором

3. **Reader** - читатели библиотеки
   - Уникальные email адреса
   - Автоматическая дата регистрации

4. **BookLoan** - записи о выдаче книг
   - Проверка доступности книги
   - Автоматический расчет статуса

### Запросы (library/services/library_queries.py)

Декларативные функции для сложных запросов:

- `get_books_after_2010_with_many_pages()` - книги после 2010 года с 300+ страницами
- `get_book_count_per_author()` - количество книг каждого автора
- `get_top_5_popular_authors_by_pages()` - топ-5 авторов по общему количеству страниц
- `get_overdue_readers()` - читатели с просроченными книгами
- `get_books_with_availability_status()` - статус доступности книг

### Функциональная обработка (library/services/data_processors.py)

Функции высшего порядка для обработки данных:

- `calculate_reading_time()` - расчет времени чтения
- `get_report_data()` - генерация комплексного отчета
- `filter_books_by_genre()` - фильтрация книг по жанрам

### Кастомные менеджеры

**BookManager** с декларативными методами:

- `available_books()` - доступные книги
- `published_after(year)` - книги после указанного года
- `with_many_pages(min_pages)` - книги с указанным количеством страниц

##  Примеры использования

### Через Django Shell

```bash
python manage.py shell
```

```python
# Получить все книги после 2010 года с 300+ страницами
from library.services.library_queries import get_books_after_2010_with_many_pages
books = get_books_after_2010_with_many_pages()
print(f"Найдено книг: {books.count()}")

# Рассчитать время чтения
from library.services.data_processors import calculate_reading_time
reading_times = calculate_reading_time(books)
for title, hours in reading_times:
    print(f"{title}: {hours} часов")

# Получить доступные книги
from library.models import Book
available = Book.objects.available_books()
print(f"Доступно книг: {available.count()}")
```

### Через API

```bash
# Получить список всех книг
curl http://127.0.0.1:8000/api/books/

# Выдать книгу читателю
curl -X POST http://127.0.0.1:8000/api/bookloans/ \
  -H "Content-Type: application/json" \
  -d '{"book": 1, "reader": 1, "loan_period_days": 14}'
```

##  Архитектура проекта

```
Dicklarativ/
├── manage.py
├── requirements.txt
├── pytest.ini
├── README.md
├── library_project/          # Настройки Django проекта
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── library/                  # Основное приложение
    ├── __init__.py
    ├── models.py             # Декларативные модели
    ├── serializers.py        # DRF сериализаторы
    ├── views.py              # API endpoints
    ├── urls.py               # Маршруты приложения
    ├── admin.py              # Админ-панель
    ├── tests.py              # Комплексные тесты
    └── services/             # Бизнес-логика
        ├── __init__.py
        ├── library_queries.py # Декларативные ORM запросы
        └── data_processors.py # Функциональная обработка
```

##  Демонстрируемые принципы

### Декларативность vs Императивность

**Императивный подход (не используется):**
```python
# "Пройтись по всем книгам в цикле, проверить условие, добавить в список"
books_after_2010 = []
for book in Book.objects.all():
    if book.publication_year > 2010 and book.pages >= 300:
        books_after_2010.append(book)
```

**Декларативный подход (используется):**
```python
# "Верни мне все книги, выпущенные после 2010 года"
books_after_2010 = Book.objects.filter(
    publication_year__gt=2010,
    pages__gte=300
)
```

### Функциональное программирование

- **Чистые функции** без побочных эффектов
- **Функции высшего порядка** (map, filter, reduce)
- **Иммутабельность** данных
- **Композиция функций**

##  Особенности реализации

### Бизнес-правила на уровне моделей

- Уникальные поля (имена авторов, email читателей, ISBN книг)
- Валидаторы для контроля данных
- Индексация для производительности

### Сложные ORM запросы

- Использование `annotate()` и `aggregate()`
- F-объекты для ссылок на поля
- Q-объекты для сложных условий
- Case/When для условной логики

### DRF интеграция

- Декларативные сериализаторы
- Кастомная валидация на уровне сериализатора
- ModelViewSet для стандартных CRUD операций

##  Отладка

Для отладки запросов используйте Django Shell:

```bash
python manage.py shell
```

Примеры отладочных команд:

```python
from library.services.library_queries import *
from library.services.data_processors import *

# Проверить количество авторов
print(f"Всего авторов: {Author.objects.count()}")

# Проверить сложный запрос
top_authors = get_top_5_popular_authors_by_pages()
for author in top_authors:
    print(f"{author.name}: {author.total_pages} страниц")

# Проверить отчет
report = get_report_data()
print(f"Статистика библиотеки: {report['executive_summary']}")
```

