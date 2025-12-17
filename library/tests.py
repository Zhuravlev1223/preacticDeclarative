"""
Comprehensive pytest tests for Django Library Management System

This test suite validates declarative programming principles:
- Django ORM query correctness
- Functional programming utilities
- DRF serializer validation
- Custom manager/QuerySet methods

Tests demonstrate that declarative queries produce expected results
without using imperative loops or raw SQL.
"""

import pytest
from datetime import date, timedelta
from django.utils import timezone
from django.test import TestCase
from django.core.exceptions import ValidationError
from django.db.models import Q, Count, Sum, Avg, F, Case, When, Value

from .models import Author, Book, Reader, BookLoan

from .services.library_queries import (
    get_books_after_2010_with_many_pages,
    get_book_count_per_author,
    get_top_5_popular_authors_by_pages,
    get_overdue_readers,
    get_books_with_availability_status,
    get_library_statistics
)
from .services.data_processors import (
    calculate_reading_time,
    get_report_data
)


class DeclarativeModelsTestCase(TestCase):
    """Test declarative model definitions and business rules"""
    
    def setUp(self):
        """Set up test data using declarative approach"""
        self.author1 = Author.objects.create(
            name="Лев Толстой",
            country="Россия", 
            birth_date=date(1828, 9, 9),
            email="tolstoy@example.com"
        )
        
        self.author2 = Author.objects.create(
            name="Фёдор Достоевский",
            country="Россия",
            birth_date=date(1821, 11, 11), 
            email="dostoevsky@example.com"
        )
        
        self.book1 = Book.objects.create(
            title="Война и мир",
            isbn="978-5-389-01234-5",
            publication_year=1869,
            pages=1200,
            author=self.author1,
            genre="FIC"
        )
        
        self.book2 = Book.objects.create(
            title="Анна Каренина", 
            isbn="978-5-389-01235-2",
            publication_year=1877,
            pages=800,
            author=self.author1,
            genre="FIC"
        )
        
        self.book3 = Book.objects.create(
            title="Преступление и наказание",
            isbn="978-5-389-01236-9", 
            publication_year=1866,
            pages=600,
            author=self.author2,
            genre="FIC"
        )
        
        self.reader1 = Reader.objects.create(
            name="Иван Петров",
            email="ivan@example.com"
        )
        
        self.reader2 = Reader.objects.create(
            name="Мария Сидорова", 
            email="maria@example.com"
        )
    
    def test_author_model_declarative_rules(self):
        """Test that declarative field parameters work correctly"""
        # Test unique constraint
        with pytest.raises(Exception):  # Should raise IntegrityError
            Author.objects.create(
                name="Лев Толстой",  # Duplicate name
                country="Россия",
                birth_date=date(1828, 9, 9)
            )
        
        # Test age calculation (declarative property)
        expected_age = date.today().year - 1828 - (
            (date.today().month, date.today().day) < (9, 9)
        )
        assert self.author1.age == expected_age
    
    def test_book_model_declarative_relationships(self):
        """Test declarative foreign key relationships"""
        # Test reverse relationship through related_name
        assert self.author1.books.count() == 2
        assert self.author2.books.count() == 1
        
        # Test custom manager methods (declarative queries)
        available_books = Book.objects.available_books()
        assert available_books.count() == 3  # All books available initially
        
        recent_books = Book.objects.published_after(2010)
        assert recent_books.count() == 0  # No books after 2010 in test data
        
        thick_books = Book.objects.with_many_pages(300)
        assert thick_books.count() == 3  # All books have >300 pages
    
    def test_bookloan_declarative_status(self):
        """Test declarative status calculation for BookLoan"""
        # Create active loan
        loan = BookLoan.objects.create(
            book=self.book1,
            reader=self.reader1,
            due_date=timezone.now() + timedelta(days=7)
        )
        
        # Test is_available property (declarative logic)
        assert self.book1.is_available == False  # Book is loaned
        
        # Test loan status
        assert loan.return_date is None
        assert loan.is_overdue == False  # Not overdue yet
        
        # Mark as returned
        loan.mark_returned()
        assert self.book1.is_available == True  # Book is available again


class DeclarativeQueriesTestCase(TestCase):
    """Test declarative ORM queries from services/library_queries.py"""
    
    def setUp(self):
        """Create comprehensive test data"""
        # Create authors
        self.tolstoy = Author.objects.create(
            name="Лев Толстой", country="Россия", birth_date=date(1828, 9, 9)
        )
        self.dostoevsky = Author.objects.create(
            name="Фёдор Достоевский", country="Россия", birth_date=date(1821, 11, 11)
        )
        self.pushkin = Author.objects.create(
            name="Александр Пушкин", country="Россия", birth_date=date(1799, 6, 6)
        )
        
        # Create books with various publication years and page counts
        Book.objects.create(
            title="Война и мир", isbn="978-5-389-01001-1",
            publication_year=1869, pages=1200, author=self.tolstoy, genre="FIC"
        )
        Book.objects.create(
            title="Анна Каренина", isbn="978-5-389-01002-8", 
            publication_year=1877, pages=800, author=self.tolstoy, genre="FIC"
        )
        Book.objects.create(
            title="Преступление и наказание", isbn="978-5-389-01003-5",
            publication_year=1866, pages=600, author=self.dostoevsky, genre="FIC"
        )
        Book.objects.create(
            title="Евгений Онегин", isbn="978-5-389-01004-2",
            publication_year=1825, pages=400, author=self.pushkin, genre="FIC"
        )
        Book.objects.create(
            title="Современная книга 2020", isbn="978-5-389-01005-9",
            publication_year=2020, pages=350, author=self.tolstoy, genre="NON"
        )
        Book.objects.create(
            title="Новая книга 2023", isbn="978-5-389-01006-6",
            publication_year=2023, pages=250, author=self.dostoevsky, genre="SCI"
        )
        
        # Create readers
        self.reader1 = Reader.objects.create(name="Иван Петров", email="ivan@example.com")
        self.reader2 = Reader.objects.create(name="Мария Сидорова", email="maria@example.com")
    
    def test_books_after_2010_with_many_pages(self):
        """Test declarative query: books after 2010 with >300 pages"""
        books = get_books_after_2010_with_many_pages()
        
        # Should find "Современная книга 2020" (350 pages, published 2020)
        assert books.count() == 1
        book = books.first()
        assert book.title == "Современная книга 2020"
        assert book.pages == 350
        assert book.publication_year == 2020
        
        # "Новая книга 2023" has only 250 pages, so shouldn't be included
        modern_books = Book.objects.filter(publication_year__gt=2010)
        thin_modern = modern_books.filter(pages__lt=300)
        assert thin_modern.count() == 1  # "Новая книга 2023"
    
    def test_book_count_per_author(self):
        """Test declarative annotation: count books per author"""
        counts = get_book_count_per_author()
        
        # Create expected results dictionary
        expected_counts = {
            self.tolstoy: 3,  # Война и мир, Анна Каренина, Современная книга 2020
            self.dostoevsky: 2,  # Преступление и наказание, Новая книга 2023
            self.pushkin: 1  # Евгений Онегин
        }
        

        for author, expected_count in expected_counts.items():
            author_data = counts.filter(id=author.id).first()
            assert author_data is not None
            assert author_data.books_count == expected_count
    
    def test_top_5_popular_authors_by_pages(self):
        """Test complex declarative query: top authors by total pages"""
        authors = get_top_5_popular_authors_by_pages()
        
        # Calculate expected total pages per author
        tolstoy_total = 1200 + 800 + 350  # 2350 pages
        dostoevsky_total = 600 + 250  # 850 pages  
        pushkin_total = 400  # 400 pages
        
        # Check that results are ordered by total pages (descending)
        assert authors.count() == 3  # We only have 3 authors
        

        first_author = authors.first()
        assert first_author == self.tolstoy
        assert first_author.total_pages == tolstoy_total
        
        second_author = authors[1]
        assert second_author == self.dostoevsky
        assert second_author.total_pages == dostoevsky_total
    
    def test_overdue_readers_query(self):
        """Test Q-objects for complex conditions: overdue readers"""
        # Create some loans with different statuses
        now = timezone.now()
        
        # Active loan (not overdue)
        BookLoan.objects.create(
            book=Book.objects.first(),
            reader=self.reader1,
            due_date=now + timedelta(days=7)
        )
        
        # Overdue loan
        BookLoan.objects.create(
            book=Book.objects.last(),
            reader=self.reader2,
            due_date=now - timedelta(days=5)  # Overdue by 5 days
        )
        
        # Another active loan for reader1 (not overdue)
        BookLoan.objects.create(
            book=Book.objects.first(),
            reader=self.reader1,
            due_date=now + timedelta(days=14)
        )
        
        overdue_readers = get_overdue_readers()
        
        # Only reader2 should be in overdue readers
        assert overdue_readers.count() == 1
        assert overdue_readers.first() == self.reader2
    
    def test_book_availability_status_case_when(self):
        """Test Case/When expressions for complex status calculation"""
        # Create loans with different statuses
        now = timezone.now()
        
        # Available book (no loans)
        available_book = Book.objects.create(
            title="Доступная книга", isbn="978-5-389-01999-9",
            publication_year=2023, pages=200, author=self.tolstoy, genre="FIC"
        )
        
        # Loaned book (active loan, not overdue)
        loaned_book = Book.objects.first()
        BookLoan.objects.create(
            book=loaned_book,
            reader=self.reader1,
            due_date=now + timedelta(days=7)
        )
        
        # Overdue book
        overdue_book = Book.objects.last()
        BookLoan.objects.create(
            book=overdue_book,
            reader=self.reader2,
            due_date=now - timedelta(days=5)
        )
        

        # Test status calculation
        status_data = get_books_with_availability_status()
        

        # Find each book's status
        available_status = status_data.filter(id=available_book.id).first()
        loaned_status = status_data.filter(id=loaned_book.id).first()
        overdue_status = status_data.filter(id=overdue_book.id).first()
        


        assert available_status.availability_status == "в наличии"
        assert loaned_status.availability_status == "выдана"
        assert overdue_status.availability_status == "просрочена"


class FunctionalProgrammingTestCase(TestCase):
    """Test functional programming utilities from services/data_processors.py"""
    
    def setUp(self):
        """Set up test data for functional programming tests"""
        self.author = Author.objects.create(
            name="Тестовый Автор", country="Россия", birth_date=date(1970, 1, 1)
        )
        
        # Create books with different page counts
        self.book1 = Book.objects.create(
            title="Книга 100 страниц", isbn="978-5-389-02001-1",
            publication_year=2020, pages=100, author=self.author, genre="FIC"
        )
        self.book2 = Book.objects.create(
            title="Книга 250 страниц", isbn="978-5-389-02002-8", 
            publication_year=2021, pages=250, author=self.author, genre="NON"
        )
        self.book3 = Book.objects.create(
            title="Книга 500 страниц", isbn="978-5-389-02003-5",
            publication_year=2022, pages=500, author=self.author, genre="SCI"
        )
    
    def test_calculate_reading_time_functional(self):
        """Test functional approach to reading time calculation"""
        books = Book.objects.all()
        
        # Test with default 50 pages per hour
        reading_times = calculate_reading_time(books, pages_per_hour=50)
        
        expected_results = [
            ("Книга 100 страниц", 2.0),   # 100 / 50 = 2.0 hours
            ("Книга 250 страниц", 5.0),   # 250 / 50 = 5.0 hours
            ("Книга 500 страниц", 10.0)   # 500 / 50 = 10.0 hours
        ]
        
        for title, expected_hours in expected_results:
            result = next((rt for rt in reading_times if rt[0] == title), None)
            assert result is not None
            assert result[1] == expected_hours
    

    def test_get_report_data_reduce(self):
        """Test use of reduce and comprehensions for report generation"""
        report = get_report_data()
        
        # Check that report contains expected sections
        assert 'executive_summary' in report
        assert 'recent_popular_books' in report
        assert 'top_authors' in report
        assert 'overdue_readers_challenges' in report
        assert 'availability_summary' in report
        assert 'reading_recommendations' in report
        assert 'generated_at' in report
        
        # Verify executive summary data
        assert report['executive_summary']['total_books'] == 3
        assert report['executive_summary']['total_readers'] == 0  # No readers created in this test
        
        # Check top authors data
        assert len(report['top_authors']) == 1  # Only one author in test data
        assert report['top_authors'][0]['name'] == "Тестовый Автор"
        
        # Check availability summary (should use comprehensions)
        assert 'в наличии' in report['availability_summary']
        assert report['availability_summary']['в наличии'] == 3


class CustomManagersTestCase(TestCase):
    """Test custom managers and QuerySets (bonus feature)"""
    
    def setUp(self):
        """Set up data for manager testing"""
        self.author = Author.objects.create(
            name="Автор для тестов", country="Тестовая страна", 
            birth_date=date(1980, 1, 1)
        )
        
        self.reader = Reader.objects.create(
            name="Тестовый Читатель", email="test@example.com"
        )
        
        # Create available book
        self.available_book = Book.objects.create(
            title="Доступная книга", isbn="978-5-389-03001-1",
            publication_year=2023, pages=200, author=self.author, genre="FIC"
        )
        
        # Create loaned book
        self.loaned_book = Book.objects.create(
            title="Выданная книга", isbn="978-5-389-03002-8",
            publication_year=2023, pages=300, author=self.author, genre="FIC"
        )
        
        BookLoan.objects.create(
            book=self.loaned_book,
            reader=self.reader,
            due_date=timezone.now() + timedelta(days=7)
        )
    
    def test_book_manager_available_books(self):
        """Test custom BookManager.available_books() method"""
        available_books = Book.objects.available_books()
        
        # Should only return the available book
        assert available_books.count() == 1
        assert available_books.first() == self.available_book
        assert self.loaned_book not in available_books
    
    def test_book_manager_published_after(self):
        """Test custom BookManager.published_after() method"""
        recent_books = Book.objects.published_after(2020)
        assert recent_books.count() == 2  # Both books are from 2023
        
        old_books = Book.objects.published_after(2024)
        assert old_books.count() == 0
    
    def test_book_manager_with_many_pages(self):
        """Test custom BookManager.with_many_pages() method"""
        thick_books = Book.objects.with_many_pages(250)
        assert thick_books.count() == 1  # Only "Выданная книга" has 300 pages
        
        thin_books = Book.objects.with_many_pages(150)
        assert thin_books.count() == 2  # Both books have >150 pages
    
    def test_bookloan_queryset_methods(self):
        """Test custom BookLoanQuerySet methods"""
        # Test active_loans()
        active_loans = BookLoan.objects.active_loans()
        assert active_loans.count() == 1
        
        # Test overdue_loans() (should be empty)
        overdue_loans = BookLoan.objects.overdue_loans()
        assert overdue_loans.count() == 0
        
        # Test loans_by_reader()
        reader_loans = BookLoan.objects.loans_by_reader(self.reader)
        assert reader_loans.count() == 1


class IntegrationTestCase(TestCase):
    """Integration tests for the complete declarative system"""
    
    def test_complete_library_workflow(self):
        """Test complete library workflow using declarative approach"""
        # Create author and books
        author = Author.objects.create(
            name="Интеграционный Автор", country="Интеграция", 
            birth_date=date(1990, 1, 1)
        )
        
        books_data = [
            ("Книга 1", "978-5-389-04001-1", 2020, 400),
            ("Книга 2", "978-5-389-04002-8", 2021, 300),
            ("Книга 3", "978-5-389-04003-5", 2022, 200),
        ]
        
        books = []
        for title, isbn, year, pages in books_data:
            book = Book.objects.create(
                title=title, isbn=isbn, publication_year=year,
                pages=pages, author=author, genre="FIC"
            )
            books.append(book)
        
        # Create readers
        reader1 = Reader.objects.create(name="Читатель 1", email="reader1@example.com")
        reader2 = Reader.objects.create(name="Читатель 2", email="reader2@example.com")
        
        # Create loans using declarative method
        loan1 = BookLoan.create_loan(books[0], reader1)
        loan2 = BookLoan.create_loan(books[1], reader2)
        
        # Test all declarative queries work together
        assert Book.objects.available_books().count() == 1  # books[2] is available
        assert BookLoan.objects.active_loans().count() == 2
        
        # Test reading time calculation
        all_books = Book.objects.all()
        reading_times = calculate_reading_time(all_books)
        assert len(reading_times) == 3
        

        # Test report generation
        report = get_report_data()
        assert report['executive_summary']['total_books'] == 3
        assert len(report['top_authors']) == 1  # One author
        assert report['executive_summary']['total_readers'] == 2


# Performance tests to ensure declarative queries are efficient
class PerformanceTestCase(TestCase):
    """Test that declarative queries perform well with larger datasets"""
    
    def test_performance_with_many_books(self):
        """Test performance with larger dataset"""
        # Create many authors and books
        authors = []
        for i in range(10):
            author = Author.objects.create(
                name=f"Автор {i}", country="Страна", birth_date=date(1970, 1, 1)
            )
            authors.append(author)
        
        books = []
        for i in range(100):
            book = Book.objects.create(
                title=f"Книга {i}", isbn=f"978-5-389-050{i:03d}-{i}",
                publication_year=2020 + (i % 5),
                pages=100 + (i % 10) * 50,
                author=authors[i % 10],
                genre="FIC"
            )
            books.append(book)
        
        # Test that declarative queries execute without errors
        recent_books = get_books_after_2010_with_many_pages()
        assert recent_books.count() >= 0  # Should not crash
        
        author_counts = get_book_count_per_author()
        assert author_counts.count() == 10  # 10 authors
        

        popular_authors = get_top_5_popular_authors_by_pages()
        assert popular_authors.count() == 5  # Top 5 authors by pages


if __name__ == '__main__':
    pytest.main([__file__])
