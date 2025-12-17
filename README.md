# Библиотечная система управления (Library Management System)

Декларативная система управления библиотекой, разработанная с использованием Django и принципов декларативного программирования.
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



## Декларативные конструкции

### Модели (library/models.py)

**В модели Author использованы:**
- `unique=True`, `db_index=True` для валидации и оптимизации
- `validators=[MinValueValidator(1800)]` для декларативной валидации

**В модели Book использованы:**
- `BookManager()` с методами `available_books()`, `published_after()`, `with_many_pages()`
- `models.Index` для декларативных индексов БД

**В модели BookLoan использованы:**
- `BookLoanQuerySet` с методами `active_loans()`, `overdue_loans()`
- `@property is_overdue` для автоматического расчета статуса

### Запросы (library/services/library_queries.py)

**Запрос №1** `get_books_after_2010_with_many_pages()`:
- Использовал `filter(publication_year__gt=2010, pages__gte=300)`

**Запрос №2** `get_book_count_per_author()`:
- Использовал `annotate(books_count=Count('books'), total_pages=Sum('books__pages'))`

**Запрос №3** `get_top_5_popular_authors_by_pages()`:
- Использовал `annotate(total_pages=Coalesce(Sum('books__pages'), 0))`
- Применил `order_by('-total_pages')[:5]` для топ-5

**Запрос №4** `get_overdue_readers()`:
- Использовал `Q-объекты`: `Q(bookloans__return_date__isnull=True, bookloans__due_date__lt=timezone.now())`

**Запрос №5** `get_books_with_availability_status()`:
- Использовал `Case/When` выражения для определения статуса
- Применил `Subquery` и `OuterRef`

### Обработка данных (library/services/data_processors.py)

**В функции calculate_reading_time():**
- Использовал `map()` и `lambda` для функционального подхода

**В функции filter_books_by_genre():**
- Использовал `reduce()` с Q-объектами

**В функции get_reading_challenges():**
- Применил `filter()` для выборки данных

### Сериализаторы (library/serializers.py)

**Использовал:**
- DRF декларативные поля: `fields`, `read_only_fields`, `source`
- Вложенные сериализаторы: `BookSerializer(source='book', read_only=True)`
- Декларативную валидацию через методы `validate_*()`

### Тесты (library/tests.py)

**Использовал:**
- Assertions для проверки ORM-запросов
- Валидацию кастомных менеджеров: `assert Book.objects.available_books().count() == 1`
- Проверку Case/When логики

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

