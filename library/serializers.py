"""
Library API - Declarative Serializers and ViewSets

This module demonstrates declarative programming with Django REST Framework:
- ModelSerializer for declarative field definitions
- Custom validation methods
- Nested serializers for related data
- Declarative business logic in serializers
"""

from rest_framework import serializers
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timedelta
from .models import Author, Book, Reader, BookLoan


class AuthorSerializer(serializers.ModelSerializer):
    """
    Declarative serializer for Author model.
    
    Demonstrates:
    - ModelSerializer inheritance
    - Custom field definitions
    - Read-only computed fields
    """
    
    books_count = serializers.ReadOnlyField(source='get_books_count')
    age = serializers.ReadOnlyField()
    
    class Meta:
        model = Author
        fields = [
            'id', 'name', 'country', 'birth_date', 'email', 
            'books_count', 'age', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'books_count', 'age']
    
    def validate_birth_date(self, value):
        """Declarative validation for reasonable birth date"""
        from datetime import date
        if value > date.today():
            raise serializers.ValidationError("Дата рождения не может быть в будущем.")
        if value < date(1800, 1, 1):
            raise serializers.ValidationError("Дата рождения не может быть ранее 1800 года.")
        return value


class BookSerializer(serializers.ModelSerializer):
    """
    Declarative serializer for Book model with nested Author.
    
    Demonstrates:
    - Nested serializers
    - Read-only computed fields
    - Custom validation methods
    """
    
    author_name = serializers.CharField(source='author.name', read_only=True)
    author_country = serializers.CharField(source='author.country', read_only=True)
    genre_display = serializers.CharField(source='get_genre_display', read_only=True)
    is_available = serializers.ReadOnlyField()
    reading_time_hours = serializers.ReadOnlyField(source='get_reading_time_hours')
    
    class Meta:
        model = Book
        fields = [
            'id', 'title', 'isbn', 'publication_year', 'pages', 
            'author', 'author_name', 'author_country', 'genre', 
            'genre_display', 'description', 'is_available', 
            'reading_time_hours', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'is_available', 'reading_time_hours']
    
    def validate_pages(self, value):
        """Declarative validation for positive page count"""
        if value <= 0:
            raise serializers.ValidationError("Количество страниц должно быть положительным числом.")
        return value
    
    def validate_publication_year(self, value):
        """Declarative validation for reasonable publication year"""
        current_year = timezone.now().year
        if value > current_year + 1:
            raise serializers.ValidationError(f"Год издания не может быть позже {current_year + 1}.")
        if value < 1800:
            raise serializers.ValidationError("Год издания не может быть ранее 1800 года.")
        return value


class ReaderSerializer(serializers.ModelSerializer):
    """
    Declarative serializer for Reader model.
    
    Demonstrates:
    - Custom field validation
    - Read-only computed fields
    - Email uniqueness validation
    """
    
    active_loans_count = serializers.ReadOnlyField()
    
    class Meta:
        model = Reader
        fields = [
            'id', 'name', 'email', 'phone', 'address', 
            'is_active', 'registration_date', 'active_loans_count'
        ]
        read_only_fields = ['id', 'registration_date', 'active_loans_count']
    
    def validate_email(self, value):
        """Declarative email validation"""
        # Check for email uniqueness (excluding current instance on updates)
        instance = getattr(self, 'instance', None)
        if instance:
            if Reader.objects.filter(email=value).exclude(id=instance.id).exists():
                raise serializers.ValidationError("Читатель с таким email уже существует.")
        else:
            if Reader.objects.filter(email=value).exists():
                raise serializers.ValidationError("Читатель с таким email уже существует.")
        return value


class BookLoanSerializer(serializers.ModelSerializer):
    """
    Declarative serializer for BookLoan with complex validation.
    
    Demonstrates:
    - Custom validation methods
    - Business logic in serializers
    - Nested serializers for related data
    - Read-only computed fields
    """
    
    # Nested serializers for readable output
    book_details = BookSerializer(source='book', read_only=True)
    reader_details = ReaderSerializer(source='reader', read_only=True)
    
    # Computed fields
    days_overdue = serializers.ReadOnlyField()
    is_overdue = serializers.ReadOnlyField()
    loan_duration_days = serializers.SerializerMethodField()
    
    class Meta:
        model = BookLoan
        fields = [
            'id', 'book', 'reader', 'loan_date', 'due_date', 
            'return_date', 'notes', 'book_details', 'reader_details',
            'days_overdue', 'is_overdue', 'loan_duration_days'
        ]
        read_only_fields = [
            'id', 'loan_date', 'book_details', 'reader_details',
            'days_overdue', 'is_overdue', 'loan_duration_days'
        ]
    
    def validate(self, data):
        """
        Declarative business logic validation.
        
        Business Rules:
        1. Book must not already be loaned (no active loans)
        2. Due date must be after loan date
        3. Reader must be active
        """
        book = data.get('book')
        reader = data.get('reader')
        due_date = data.get('due_date')
        
        # Rule 1: Check if book is already loaned
        if book:
            active_loans = BookLoan.objects.filter(
                book=book,
                return_date__isnull=True
            )
            
            # If updating existing loan, exclude it from check
            if self.instance:
                active_loans = active_loans.exclude(id=self.instance.id)
            
            if active_loans.exists():
                active_loan = active_loans.first()
                raise serializers.ValidationError({
                    'book': f"Книга '{book.title}' уже выдана читателю {active_loan.reader.name}."
                })
        
        # Rule 2: Validate due date
        if due_date and book:
            # For new loans, set default due date if not provided
            if not self.instance:  # Creating new loan
                if not due_date:
                    due_date = timezone.now() + timedelta(days=14)
                    data['due_date'] = due_date
                else:
                    # Validate that due date is in the future
                    if due_date <= timezone.now():
                        raise serializers.ValidationError({
                            'due_date': 'Дата возврата должна быть в будущем.'
                        })
            
            # Rule 3: Check reader is active
            if reader and not reader.is_active:
                raise serializers.ValidationError({
                    'reader': 'Нельзя выдавать книги неактивным читателям.'
                })
        
        return data
    
    def validate_due_date(self, value):
        """Declarative validation for due date"""
        if value and value <= timezone.now():
            raise serializers.ValidationError('Дата возврата должна быть в будущем.')
        return value
    
    def create(self, validated_data):
        """
        Declarative method for creating loans with business logic.
        
        This method encapsulates the business logic for loan creation
        rather than using imperative statements.
        """
        book = validated_data['book']
        reader = validated_data['reader']
        due_date = validated_data.get('due_date')
        
        # Use the declarative method from the model
        try:
            loan = BookLoan.create_loan(book, reader)
            if due_date and due_date != loan.due_date:
                loan.due_date = due_date
                loan.save()
            return loan
        except ValueError as e:
            raise serializers.ValidationError(str(e))
    
    def update(self, instance, validated_data):
        """
        Declarative method for updating loans.
        
        Special handling for return operations.
        """
        return_date = validated_data.get('return_date')
        
        if return_date and not instance.return_date:
            # Mark as returned
            instance.mark_returned()
        else:
            # Update other fields normally
            super().update(instance, validated_data)
        
        return instance
    
    def get_loan_duration_days(self, obj):
        """Calculate loan duration in days"""
        if obj.return_date:
            duration = (obj.return_date - obj.loan_date).days
        else:
            duration = (timezone.now() - obj.loan_date).days
        return duration


class BookLoanCreateSerializer(BookLoanSerializer):
    """
    Specialized serializer for loan creation with simplified fields.
    
    Demonstrates:
    - Inheritance for specialized use cases
    - Simplified field set for create operations
    """
    
    class Meta(BookLoanSerializer.Meta):
        fields = ['book', 'reader', 'due_date', 'notes']
        read_only_fields = []
    
    def validate(self, data):
        # Apply parent validation
        validated_data = super().validate(data)
        
        # Add loan-specific validations
        book = validated_data.get('book')
        reader = validated_data.get('reader')
        
        if book and reader:
            # Check if reader already has too many active loans
            active_loans_count = BookLoan.objects.filter(
                reader=reader,
                return_date__isnull=True
            ).count()
            
            if active_loans_count >= 5:  # Business rule: max 5 active loans
                raise serializers.ValidationError({
                    'reader': 'Читатель уже имеет максимальное количество активных выдач (5).'
                })
        
        return validated_data


class BookLoanReturnSerializer(BookLoanSerializer):
    """
    Specialized serializer for loan returns.
    
    Demonstrates:
    - Minimal field set for return operations
    - Focused business logic
    """
    
    class Meta(BookLoanSerializer.Meta):
        fields = ['return_date', 'notes']
        read_only_fields = []


class LibraryStatisticsSerializer(serializers.Serializer):
    """
    Declarative serializer for library statistics.
    
    Demonstrates:
    - Custom serializer for non-model data
    - Structured data representation
    """
    
    books = serializers.DictField()
    loans = serializers.DictField()
    readers = serializers.DictField()
    generated_at = serializers.DateTimeField()
    
    def to_representation(self, instance):
        """Transform statistics data into API response format"""
        data = super().to_representation(instance)
        
        # Add calculated fields
        if instance['books']['total_books'] > 0:
            data['utilization_rate'] = round(
                (instance['loans']['active_loans'] / instance['books']['total_books']) * 100, 1
            )
        else:
            data['utilization_rate'] = 0
        
        # Add reader activity metrics
        if instance['readers']['total_readers'] > 0:
            data['active_reader_rate'] = round(
                (instance['readers']['active_readers'] / instance['readers']['total_readers']) * 100, 1
            )
        else:
            data['active_reader_rate'] = 0
        
        return data


class ReadingTimeSerializer(serializers.Serializer):
    """
    Serializer for reading time calculations.
    
    Demonstrates:
    - Input validation
    - Calculated response fields
    """
    
    book_ids = serializers.ListField(
        child=serializers.IntegerField(),
        help_text="Список ID книг для расчета времени чтения"
    )
    pages_per_hour = serializers.IntegerField(
        default=50,
        min_value=10,
        max_value=200,
        help_text="Скорость чтения в страницах в час"
    )
    
    def validate_book_ids(self, value):
        """Validate that all book IDs exist"""
        if not value:
            raise serializers.ValidationError("Список ID книг не может быть пустым.")
        
        # Check if all books exist
        existing_books = Book.objects.filter(id__in=value).values_list('id', flat=True)
        missing_books = set(value) - set(existing_books)
        
        if missing_books:
            raise serializers.ValidationError(
                f"Книги с ID {list(missing_books)} не найдены."
            )
        
        return value
    

    def create(self, validated_data):
        """Calculate reading times for the specified books"""
        from library.services.data_processors import calculate_reading_time
        
        book_ids = validated_data['book_ids']
        pages_per_hour = validated_data['pages_per_hour']
        
        books = Book.objects.filter(id__in=book_ids)
        reading_times = calculate_reading_time(books, pages_per_hour)
        
        return {
            'books': reading_times,
            'total_time_hours': sum(time for _, time in reading_times),
            'pages_per_hour': pages_per_hour
        }
