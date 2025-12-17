"""
Library Queries - Declarative ORM Queries Module

This module demonstrates declarative programming principles using Django ORM:
- Complex queries built using method chaining
- No raw SQL or imperative loops for filtering
- Use of annotate(), aggregate(), F(), Q objects
- Case/When expressions for complex calculations
"""





from django.db.models import (
    QuerySet, Count, Sum, Avg, Q, Case, When, Value, 
    IntegerField, CharField, F, Max, Min
)
from django.db.models import DurationField
from django.db.models.functions import Coalesce
from datetime import datetime, timedelta
from django.utils import timezone


def get_books_after_2010_with_many_pages():
    """
    Declarative Query 1: Все книги, выпущенные после 2010 года, 
    с количеством страниц больше 300.
    
    Demonstrates:
    - Method chaining for filtering
    - Multiple field filtering in single query
    - Database-level filtering (no Python loops)
    """
    from library.models import Book
    
    books = (Book.objects
             .filter(
                 publication_year__gt=2010,  # Published after 2010
                 pages__gte=300              # 300+ pages
             )
             .select_related('author')      # Optimize foreign key access
             .order_by('publication_year', 'title'))
    
    return books


def get_book_count_per_author():
    """
    Declarative Query 2: Количество книг каждого автора.
    
    Demonstrates:
    - annotate() for aggregation
    - Grouping by author
    - Multiple aggregation functions
    """
    from library.models import Author, Book
    
    authors_with_counts = (Author.objects
                          .annotate(
                              books_count=Count('books', distinct=True),
                              total_pages=Sum('books__pages'),
                              avg_pages=Avg('books__pages'),
                              latest_book_year=Max('books__publication_year')
                          )
                          .filter(books_count__gt=0)  # Only authors with books
                          .order_by('-books_count'))
    
    return authors_with_counts



def get_top_5_popular_authors_by_pages():
    """
    Declarative Query 3: Топ-5 самых популярных авторов 
    по общему количеству страниц в их книгах.
    
    Demonstrates:
    - Complex aggregation with Sum
    - Ordering by calculated field
    - Limiting results
    - Subquery for ranking
    """
    from library.models import Author, Book
    
    # Using simple aggregation approach
    authors_ranked = (Author.objects
                     .annotate(
                         total_pages=Coalesce(Sum('books__pages'), 0),
                         books_count=Count('books', distinct=True),
                         avg_pages=Avg('books__pages')
                     )
                     .filter(total_pages__gt=0)
                     .order_by('-total_pages')[:5])
    
    return authors_ranked


def get_overdue_readers():
    """
    Declarative Query 4: Список читателей, которые сейчас имеют 
    просроченные книги (дата возврата факт. = NULL, 
    а планируемая дата < сегодня).
    
    Demonstrates:
    - Q-objects for complex conditions
    - Subqueries for related data
    - Null handling
    - Date comparisons
    """
    from library.models import Reader, BookLoan
    from django.utils import timezone
    

    # Using Q-objects for complex logic
    overdue_condition = Q(
        bookloans__return_date__isnull=True,  # Not returned yet
        bookloans__due_date__lt=timezone.now()  # Due date passed
    )
    
    overdue_readers = (Reader.objects
                      .filter(overdue_condition)
                      .distinct()  # Remove duplicates if reader has multiple overdue books
                      .annotate(
                          overdue_books_count=Count('bookloans', filter=overdue_condition),
                          total_overdue_pages=Sum(
                              'bookloans__book__pages',
                              filter=overdue_condition
                          )
                      )
                      .order_by('-overdue_books_count', 'name'))
    
    return overdue_readers


def get_books_with_availability_status():
    """
    Declarative Query 5: Сложный запрос - Для каждой книги вычислить её 
    "статус доступности": "в наличии", "выдана", "просрочена".
    Использовать annotate() с Case и When.
    
    Demonstrates:
    - Case/When expressions for conditional logic
    - Subquery for related loan data
    - Complex business logic in declarative form
    - Multiple status determination
    """
    from library.models import Book, BookLoan
    from django.utils import timezone
    from django.db.models import OuterRef, Subquery, When, Case, Value
    
    # Get the most recent loan for each book
    latest_loan = BookLoan.objects.filter(
        book=OuterRef('pk')
    ).order_by('-loan_date')[:1]
    
    # Annotate with loan information
    books_with_status = (Book.objects
                        .alias(
                            latest_loan_date=Subquery(latest_loan.values('loan_date')[:1]),
                            latest_due_date=Subquery(latest_loan.values('due_date')[:1]),
                            latest_return_date=Subquery(latest_loan.values('return_date')[:1]),
                            is_loaned=Subquery(
                                BookLoan.objects.filter(
                                    book=OuterRef('pk'),
                                    return_date__isnull=True
                                ).values('id')[:1]
                            )
                        )
                        .annotate(
                            # Determine status using Case/When
                            availability_status=Case(
                                # Available: never loaned or last loan returned
                                When(
                                    Q(is_loaned__isnull=True) | 
                                    Q(latest_return_date__isnull=False),
                                    then=Value('в наличии')
                                ),
                                # Overdue: loaned and due date passed
                                When(
                                    Q(is_loaned__isnull=False) & 
                                    Q(latest_due_date__lt=timezone.now()),
                                    then=Value('просрочена')
                                ),
                                # Loaned: loaned but not overdue
                                When(
                                    Q(is_loaned__isnull=False) & 
                                    Q(latest_due_date__gte=timezone.now()),
                                    then=Value('выдана')
                                ),
                                default=Value('неизвестно'),
                                output_field=CharField()
                            )
                        )
                        .select_related('author')
                        .order_by('availability_status', 'title'))
    
    return books_with_status


def get_library_statistics():
    """
    Declarative Query: Comprehensive library statistics.
    
    Demonstrates:
    - Multiple aggregations in single query
    - Complex calculations using annotations
    - Business intelligence queries
    """
    from library.models import Book, Author, Reader, BookLoan
    from django.db.models import Q
    from django.utils import timezone
    
    # Books statistics
    books_stats = Book.objects.aggregate(
        total_books=Count('id'),
        total_pages=Sum('pages'),
        avg_pages=Avg('pages'),
        books_after_2010=Count('id', filter=Q(publication_year__gt=2010)),
        books_before_2000=Count('id', filter=Q(publication_year__lt=2000)),
        unique_authors=Count('author', distinct=True)
    )
    
    # Loans statistics
    current_date = timezone.now()
    loans_stats = BookLoan.objects.aggregate(
        total_loans=Count('id'),
        active_loans=Count('id', filter=Q(return_date__isnull=True)),
        overdue_loans=Count(
            'id', 
            filter=Q(return_date__isnull=True, due_date__lt=current_date)
        ),

        avg_loan_days=Avg(
            Case(
                When(return_date__isnull=False, then=F('return_date') - F('loan_date')),
                default=current_date - F('loan_date'),
                output_field=DurationField()
            )
        )
    )
    
    # Reader statistics
    readers_stats = Reader.objects.aggregate(
        total_readers=Count('id'),
        active_readers=Count('id', filter=Q(is_active=True)),
        readers_with_overdue=Count(
            'id',

            filter=Q(
                bookloans__return_date__isnull=True,
                bookloans__due_date__lt=current_date
            ),
            distinct=True
        )
    )
    
    # Combine all statistics
    library_stats = {
        'books': books_stats,
        'loans': loans_stats,
        'readers': readers_stats,
        'generated_at': timezone.now()
    }
    
    return library_stats


def get_books_loaned_in_period(start_date, end_date):
    """
    Declarative Query: Books loaned in a specific period.
    
    Demonstrates:
    - Date range filtering
    - Time-based analytics
    - Business reporting queries
    """
    from library.models import BookLoan
    
    loans_in_period = (BookLoan.objects
                      .filter(
                          loan_date__date__gte=start_date,
                          loan_date__date__lte=end_date
                      )
                      .select_related('book__author', 'reader')
                      .order_by('-loan_date'))
    
    return loans_in_period


def get_author_productivity_analysis():
    """
    Declarative Query: Author productivity analysis.
    
    Demonstrates:
    - Complex annotations with multiple fields
    - Ranking and ordering
    - Business intelligence calculations
    """
    from library.models import Author, Book
    
    author_analysis = (Author.objects
                      .annotate(
                          books_count=Count('books', distinct=True),
                          total_pages=Coalesce(Sum('books__pages'), 0),
                          avg_book_pages=Avg('books__pages'),
                          latest_publication=Max('books__publication_year'),
                          earliest_publication=Min('books__publication_year'),
                          career_span=Max('books__publication_year') - Min('books__publication_year'),
                          productivity_score=Case(
                              When(books_count__gt=5, then=Value('высокая')),
                              When(books_count__gt=2, then=Value('средняя')),
                              When(books_count__gt=0, then=Value('низкая')),
                              default=Value('нет книг'),
                              output_field=CharField()
                          )
                      )
                      .filter(books_count__gt=0)
                      .order_by('-total_pages', '-books_count'))
    
    return author_analysis


# Performance optimization helpers
def get_optimized_books_query():
    """
    Demonstrates query optimization techniques:
    - select_related for foreign keys
    - prefetch_related for many-to-many
    - Only necessary fields
    """
    from library.models import Book
    
    # Optimized query with select_related
    optimized_books = (Book.objects
                      .select_related('author')
                      .only(
                          'title', 'isbn', 'publication_year', 'pages', 'genre',
                          'author__name', 'author__country'
                      )
                      .order_by('title'))
    
    return optimized_books


def get_loans_with_book_details():
    """
    Demonstrates complex joins and related data loading.
    """
    from library.models import BookLoan
    
    loans_with_details = (BookLoan.objects
                         .select_related('book__author', 'reader')
                         .prefetch_related('book__bookloans')
                         .order_by('-loan_date')[:100])  # Limit for performance
    
    return loans_with_details
