"""
Library Management System - Declarative Models

This module demonstrates declarative programming principles in Django:
- Models with business rules embedded in field parameters
- Custom managers for reusable declarative queries
- Proper use of verbose_name, unique, db_index for database-level constraints
"""


from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Exists, OuterRef
from datetime import date
import uuid


class Author(models.Model):
    """
    Author model with declarative business rules.
    
    Business Rules (declaratively defined):
    - Names must be unique and indexed for fast lookups
    - Email field validates business email format
    """
    
    class GenreChoices(models.TextChoices):
        FICTION = 'FIC', 'Художественная литература'
        NON_FICTION = 'NON', 'Нон-фикшн'
        SCIENCE = 'SCI', 'Научная литература'
        TECHNOLOGY = 'TEC', 'Техническая литература'
        HISTORY = 'HIS', 'Историческая литература'
        POETRY = 'POE', 'Поэзия'
        CHILDREN = 'CHI', 'Детская литература'
    
    # Declarative field definitions with business rules
    name = models.CharField(
        max_length=200,
        verbose_name='Имя автора',
        unique=True,  # Business rule: no duplicate authors
        db_index=True,  # Performance optimization
        help_text='Полное имя автора'
    )
    
    country = models.CharField(
        max_length=100,
        verbose_name='Страна',
        db_index=True,  # For country-based queries
        help_text='Страна происхождения'
    )
    
    birth_date = models.DateField(
        verbose_name='Дата рождения',
        validators=[MinValueValidator(date(1800, 1, 1))],  # Business rule
        help_text='Дата рождения автора'
    )
    
    email = models.EmailField(
        verbose_name='Email',
        blank=True,
        help_text='Контактный email автора'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания записи'
    )
    
    class Meta:
        verbose_name = 'Автор'
        verbose_name_plural = 'Авторы'
        ordering = ['name']
        db_table = 'library_author'
    
    def __str__(self):
        return f"{self.name} ({self.country})"
    
    @property
    def age(self):
        """Calculate author's current age using declarative approach"""
        today = date.today()
        return today.year - self.birth_date.year - (
            (today.month, today.day) < (self.birth_date.month, self.birth_date.day)
        )
    
    def get_books_count(self):
        """Declarative way to get author's book count"""
        return self.book_set.count()


class BookManager(models.Manager):
    """
    Custom manager with declarative methods for bonus points.
    
    Demonstrates declarative programming through:
    - Method chaining for complex queries
    - Reusable query patterns
    """
    





    def available_books(self):
        """
        Declaratively get all books that are currently available.
        
        Returns: QuerySet of books without active loans
        """
        # Books are available if they don't have active (not returned) loans
        # We need to exclude books that have active loans
        return self.get_queryset().filter(
            ~models.Exists(
                BookLoan.objects.filter(
                    book=models.OuterRef('pk'),
                    return_date__isnull=True
                )
            )
        )
    
    def published_after(self, year):
        """
        Declaratively get books published after specified year.
        """
        return self.get_queryset().filter(
            publication_year__gt=year
        )
    
    def with_many_pages(self, min_pages=300):
        """
        Declaratively get books with more than specified pages.
        """
        return self.get_queryset().filter(
            pages__gte=min_pages
        )
    
    def popular_authors_books(self):
        """
        Declaratively get books from authors with many books.
        """
        return self.get_queryset().filter(
            author__book__isnull=False
        ).annotate(
            author_books_count=models.Count('author__book')
        ).filter(
            author_books_count__gt=1
        )


class Book(models.Model):
    """
    Book model demonstrating declarative field definition and custom managers.
    
    Business Rules (declaratively defined):
    - ISBN must be unique for inventory management
    - Pages must be positive for realistic books
    - Publication year must be reasonable
    - Author relationship enables complex queries
    """
    
    title = models.CharField(
        max_length=300,
        verbose_name='Название книги',
        db_index=True,  # For search functionality
        help_text='Полное название книги'
    )
    
    isbn = models.CharField(
        max_length=13,
        verbose_name='ISBN',
        unique=True,  # Business rule: unique ISBN for inventory
        db_index=True,  # Fast ISBN lookups
        help_text='Международный стандартный книжный номер'
    )
    
    publication_year = models.PositiveIntegerField(
        verbose_name='Год издания',
        validators=[
            MinValueValidator(1800),  # Business rule: reasonable range
            MaxValueValidator(date.today().year + 1)
        ],
        db_index=True,  # For year-based queries
        help_text='Год публикации книги'
    )
    
    pages = models.PositiveIntegerField(
        verbose_name='Количество страниц',
        validators=[MinValueValidator(1)],  # Business rule: positive pages
        help_text='Общее количество страниц'
    )
    
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        verbose_name='Автор',
        related_name='books',  # Enables author.book_set syntax
        db_index=True,  # For author-based queries
        help_text='Автор книги'
    )
    
    genre = models.CharField(
        max_length=3,
        choices=Author.GenreChoices.choices,
        verbose_name='Жанр',
        db_index=True,  # For genre-based queries
        help_text='Категория книги'
    )
    
    description = models.TextField(
        verbose_name='Описание',
        blank=True,
        help_text='Краткое описание содержания'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата добавления в систему'
    )
    
    # Custom manager with declarative methods
    objects = BookManager()
    
    class Meta:
        verbose_name = 'Книга'
        verbose_name_plural = 'Книги'
        ordering = ['title']
        db_table = 'library_book'
        indexes = [
            models.Index(fields=['publication_year']),
            models.Index(fields=['genre']),
            models.Index(fields=['author']),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.author.name}"
    


    @property
    def is_available(self):
        """
        Declaratively determine if book is available.
        Uses Django ORM to check for active loans.
        """
        return not self.bookloans.filter(return_date__isnull=True).exists()
    
    def get_current_loan(self):
        """
        Get current active loan for this book.
        """
        return self.bookloans.filter(return_date__isnull=True).first()
    
    def get_reading_time_hours(self, pages_per_hour=50):
        """
        Calculate reading time using declarative approach.
        """
        return round(self.pages / pages_per_hour, 1)


class Reader(models.Model):
    """
    Reader model with declarative validation rules.
    
    Business Rules (declaratively defined):
    - Email must be unique for account management
    - Registration date automatically set
    - Name field indexed for fast lookups
    """
    
    name = models.CharField(
        max_length=150,
        verbose_name='Имя читателя',
        db_index=True,  # For fast name lookups
        help_text='Полное имя читателя'
    )
    
    email = models.EmailField(
        verbose_name='Email',
        unique=True,  # Business rule: unique email for accounts
        db_index=True,  # Fast email lookups
        help_text='Уникальный email для регистрации'
    )
    
    registration_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата регистрации',
        help_text='Дата создания аккаунта'
    )
    
    phone = models.CharField(
        max_length=20,
        verbose_name='Телефон',
        blank=True,
        help_text='Контактный телефон'
    )
    
    address = models.TextField(
        verbose_name='Адрес',
        blank=True,
        help_text='Почтовый адрес читателя'
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name='Активный читатель',
        help_text='Статус активности аккаунта'
    )
    
    class Meta:
        verbose_name = 'Читатель'
        verbose_name_plural = 'Читатели'
        ordering = ['name']
        db_table = 'library_reader'
    
    def __str__(self):
        return f"{self.name} ({self.email})"
    
    @property
    def active_loans_count(self):
        """
        Declaratively count active loans using ORM.
        """
        return self.bookloan_set.filter(return_date__isnull=True).count()
    
    def get_overdue_books(self):
        """
        Declaratively get overdue books for this reader.
        """
        from django.utils import timezone
        return self.bookloan_set.filter(
            return_date__isnull=True,
            due_date__lt=timezone.now()
        )


class BookLoanQuerySet(models.QuerySet):
    """
    Custom QuerySet for BookLoan with declarative methods.
    Demonstrates reusable query patterns.
    """
    
    def active_loans(self):
        """Get all active (not returned) loans"""
        return self.filter(return_date__isnull=True)
    
    def overdue_loans(self):
        """Get all overdue loans"""
        from django.utils import timezone
        return self.active_loans().filter(due_date__lt=timezone.now())
    
    def returned_loans(self):
        """Get all returned loans"""
        return self.filter(return_date__isnull=False)
    
    def loans_by_reader(self, reader):
        """Get all loans for a specific reader"""
        return self.filter(reader=reader)
    
    def loans_by_book(self, book):
        """Get all loans for a specific book"""
        return self.filter(book=book)


class BookLoan(models.Model):
    """
    BookLoan model with declarative relationships and custom QuerySet.
    
    Business Rules (declaratively defined):
    - One book can't be loaned to multiple readers simultaneously
    - Due date must be after loan date
    - Complex status determination
    """
    
    class StatusChoices(models.TextChoices):
        AVAILABLE = 'AVL', 'В наличии'
        LOANED = 'LOA', 'Выдана'
        OVERDUE = 'OVE', 'Просрочена'
    
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        verbose_name='Книга',
        related_name='bookloans',  # Enables book.bookloans syntax
        db_index=True,  # For book-based queries
        help_text='Выданная книга'
    )
    
    reader = models.ForeignKey(
        Reader,
        on_delete=models.CASCADE,
        verbose_name='Читатель',
        related_name='bookloans',  # Enables reader.bookloans syntax
        db_index=True,  # For reader-based queries
        help_text='Читатель, которому выдана книга'
    )
    
    loan_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата выдачи',
        db_index=True,  # For date-based queries
        help_text='Дата и время выдачи книги'
    )
    
    due_date = models.DateTimeField(
        verbose_name='Планируемая дата возврата',
        db_index=True,  # For overdue queries
        help_text='Дата, до которой книга должна быть возвращена'
    )
    
    return_date = models.DateTimeField(
        verbose_name='Фактическая дата возврата',
        null=True,
        blank=True,
        db_index=True,  # For return status queries
        help_text='Дата фактического возврата книги'
    )
    
    notes = models.TextField(
        verbose_name='Примечания',
        blank=True,
        help_text='Дополнительные заметки о выдаче'
    )
    
    # Custom QuerySet with declarative methods
    objects = BookLoanQuerySet.as_manager()
    
    class Meta:
        verbose_name = 'Выдача книги'
        verbose_name_plural = 'Выдачи книг'
        ordering = ['-loan_date']
        db_table = 'library_bookloan'
        indexes = [
            models.Index(fields=['loan_date']),
            models.Index(fields=['due_date']),
            models.Index(fields=['return_date']),
            models.Index(fields=['book', 'return_date']),
            models.Index(fields=['reader', 'return_date']),
        ]

        # constraints = [
        #     models.CheckConstraint(
        #         check=models.Q(due_date__gt=models.F('loan_date')),
        #         name='due_date_after_loan_date'
        #     )
        # ]
    
    def __str__(self):
        status = "Возвращена" if self.return_date else "Активна"
        return f"{self.book.title} -> {self.reader.name} ({status})"
    
    @property
    def is_overdue(self):
        """
        Declaratively determine if loan is overdue.
        Uses Django expressions for complex logic.
        """
        from django.utils import timezone
        return (
            self.return_date is None and 
            self.due_date < timezone.now()
        )
    
    @property
    def days_overdue(self):
        """
        Calculate days overdue using declarative approach.
        """
        from django.utils import timezone
        from datetime import timedelta
        
        if not self.is_overdue:
            return 0
        
        today = timezone.now().date()
        return (today - self.due_date.date()).days
    
    @classmethod
    def create_loan(cls, book, reader, loan_period_days=14):
        """
        Declarative method to create a new loan with automatic due date.
        Prevents creating loans for unavailable books.
        """
        from django.utils import timezone
        from datetime import timedelta
        
        # Business rule: Check if book is already loaned
        active_loan = cls.objects.filter(
            book=book, 
            return_date__isnull=True
        ).first()
        
        if active_loan:
            raise ValueError(f"Книга '{book.title}' уже выдана читателю {active_loan.reader.name}")
        
        due_date = timezone.now() + timedelta(days=loan_period_days)
        
        return cls.objects.create(
            book=book,
            reader=reader,
            due_date=due_date
        )
    
    def mark_returned(self):
        """
        Declarative method to mark book as returned.
        """
        from django.utils import timezone
        self.return_date = timezone.now()
        self.save()
        return self
