"""
Data Processors - Functional Programming Module

This module demonstrates functional programming principles in Python:
- Pure functions (no side effects, deterministic output)
- Immutability (no data modification, return new data structures)
- Higher-order functions (map, filter, reduce)
- Function composition and chaining
- List/dict comprehensions and generators
"""

from functools import reduce
from typing import List, Tuple, Dict, Any, Iterator
from operator import add, mul
from datetime import datetime, timedelta
from django.db.models import QuerySet


def calculate_reading_time(book_list: QuerySet, pages_per_hour: int = 50) -> List[Tuple[str, float]]:
    """
    Pure function: Calculate reading time for a list of books.
    
    Args:
        book_list: Django QuerySet of Book objects
        pages_per_hour: Reading speed in pages per hour (default: 50)
    
    Returns:
        List of tuples (book_title, reading_time_in_hours)
    
    Demonstrates:
    - map() for transformation
    - lambda functions
    - List comprehensions
    - Pure function (no side effects)
    """
    # Using map and lambda (functional approach)
    result_map = list(map(
        lambda book: (book.title, round(book.pages / pages_per_hour, 1)),
        book_list
    ))
    
    # Alternative using list comprehension (declarative)
    result_comprehension = [
        (book.title, round(book.pages / pages_per_hour, 1))
        for book in book_list
    ]
    
    return result_map  # Both approaches give same result


def filter_books_by_genre(book_list: QuerySet, genres: List[str]) -> QuerySet:
    """
    Pure function: Filter books by genre using functional approach.
    
    Args:
        book_list: Django QuerySet of Book objects
        genres: List of genres to filter by
    
    Returns:
        Filtered QuerySet
    
    Demonstrates:
    - Filter with complex condition
    - Q-objects for database-level filtering
    """
    from django.db.models import Q
    
    # Functional approach using reduce for complex OR conditions
    if not genres:
        return book_list
    
    # Build Q-object using reduce and operator
    genre_filter = reduce(
        lambda q, genre: q | Q(genre=genre),
        [Q()],  # Start with empty Q-object
        *genres
    )
    
    return book_list.filter(genre_filter)


def get_books_with_reading_time(book_list: QuerySet, pages_per_hour: int = 50) -> List[Dict[str, Any]]:
    """
    Pure function: Transform books into enriched data structure.
    
    Args:
        book_list: Django QuerySet of Book objects
        pages_per_hour: Reading speed
    
    Returns:
        List of dictionaries with book data and calculated fields
    
    Demonstrates:
    - map() with named function
    - Dictionary comprehensions
    - Complex transformations
    """
    def enrich_book_data(book):
        """Named function for mapping (more readable than lambda)"""
        return {
            'id': book.id,
            'title': book.title,
            'author': book.author.name,
            'pages': book.pages,
            'genre': book.get_genre_display(),
            'publication_year': book.publication_year,
            'reading_time_hours': round(book.pages / pages_per_hour, 1),
            'reading_time_formatted': f"{round(book.pages / pages_per_hour, 1)} ч.",
            'is_recent': book.publication_year >= 2020,
            'is_classic': book.publication_year < 1950,
            'genre_category': 'tech' if book.genre in ['TEC', 'SCI'] else 'literature'
        }
    
    # Map over the QuerySet
    return list(map(enrich_book_data, book_list))


def group_books_by_author(book_list: QuerySet) -> Dict[str, List[Dict[str, Any]]]:
    """
    Pure function: Group books by author using functional approach.
    
    Args:
        book_list: Django QuerySet of Book objects
    
    Returns:
        Dictionary {author_name: [book_data_list]}
    
    Demonstrates:
    - reduce() for aggregation
    - Dictionary comprehensions
    - Immutable data transformation
    """
    # Convert to list of dictionaries first
    books_data = get_books_with_reading_time(book_list)
    
    # Functional grouping using reduce
    def group_books(acc, book):
        author = book['author']
        if author not in acc:
            acc[author] = []
        acc[author].append(book)
        return acc
    
    grouped_books = reduce(group_books, books_data, {})
    
    # Sort books within each author group
    for author in grouped_books:
        grouped_books[author].sort(key=lambda book: book['title'])
    
    return grouped_books


def get_reading_challenges(books_data: List[Dict[str, Any]], 
                          max_hours_per_week: int = 10) -> List[Dict[str, Any]]:
    """
    Pure function: Generate reading challenges based on books and time constraints.
    
    Args:
        books_data: List of book data dictionaries
        max_hours_per_week: Maximum reading time per week
    
    Returns:
        List of challenge recommendations
    
    Demonstrates:
    - filter() for selection
    - Complex calculations
    - Immutable transformations
    """
    # Filter books that fit in weekly reading time
    suitable_books = list(filter(
        lambda book: book['reading_time_hours'] <= max_hours_per_week,
        books_data
    ))
    
    # Sort by reading time (shortest first)
    suitable_books.sort(key=lambda book: book['reading_time_hours'])
    
    # Generate challenges
    challenges = []
    
    # Challenge 1: Quick reads (under 5 hours)
    quick_reads = list(filter(
        lambda book: book['reading_time_hours'] <= 5,
        suitable_books
    ))
    
    if quick_reads:
        challenges.append({
            'type': 'quick_reads',
            'title': 'Быстрые чтения',
            'description': f'Прочтите {len(quick_reads)} книги за неделю',
            'books': quick_reads[:3],  # Top 3 recommendations
            'total_time': sum(book['reading_time_hours'] for book in quick_reads[:3])
        })
    
    # Challenge 2: Deep dive (long books)
    long_books = list(filter(
        lambda book: book['reading_time_hours'] > 10,
        books_data
    ))
    
    if long_books:
        challenges.append({
            'type': 'deep_dive',
            'title': 'Глубокое погружение',
            'description': 'Выберите одну объемную книгу для детального изучения',
            'books': long_books[:2],
            'total_time': long_books[0]['reading_time_hours'] if long_books else 0
        })
    
    # Challenge 3: Mixed genre exploration
    genres = set(book['genre_category'] for book in books_data)
    if len(genres) > 1:
        mixed_books = []
        for genre in list(genres)[:2]:  # Take 2 different genres
            genre_books = list(filter(
                lambda book: book['genre_category'] == genre,
                books_data
            ))
            if genre_books:
                mixed_books.append(genre_books[0])  # Take one from each genre
        
        if mixed_books:
            challenges.append({
                'type': 'mixed_genres',
                'title': 'Исследование жанров',
                'description': 'Прочитайте книги разных жанров для расширения кругозора',
                'books': mixed_books,
                'total_time': sum(book['reading_time_hours'] for book in mixed_books)
            })
    
    return challenges


def get_report_data() -> Dict[str, Any]:
    """
    Pure function: Generate comprehensive library report data.
    
    This function uses queries from library_queries.py and transforms
    them into ready-to-use data for templates or API responses.
    
    Returns:
        Dictionary with structured report data
    
    Demonstrates:
    - Function composition
    - Complex data aggregation
    - Immutable data structures
    - reduce() for calculations
    """
    # Import queries (avoid circular imports)
    from .library_queries import (
        get_books_after_2010_with_many_pages,
        get_book_count_per_author,
        get_top_5_popular_authors_by_pages,
        get_overdue_readers,
        get_books_with_availability_status,
        get_library_statistics
    )
    
    # Gather all data using declarative queries
    books_recent = get_books_after_2010_with_many_pages()
    authors_stats = get_book_count_per_author()
    top_authors = get_top_5_popular_authors_by_pages()
    overdue_readers = get_overdue_readers()
    books_status = get_books_with_availability_status()
    library_stats = get_library_statistics()
    
    # Transform data using functional approach
    report_data = {
        # Executive summary
        'executive_summary': {
            'total_books': library_stats['books']['total_books'],
            'total_readers': library_stats['readers']['total_readers'],
            'active_loans': library_stats['loans']['active_loans'],
            'overdue_loans': library_stats['loans']['overdue_loans'],
            'utilization_rate': round(
                (library_stats['loans']['active_loans'] / 
                 library_stats['books']['total_books']) * 100, 1
            ) if library_stats['books']['total_books'] > 0 else 0
        },
        
        # Recent popular books
        'recent_popular_books': [
            {
                'title': book.title,
                'author': book.author.name,
                'pages': book.pages,
                'year': book.publication_year,
                'genre': book.get_genre_display()
            }
            for book in books_recent[:10]
        ],
        

        # Top authors analysis
        'top_authors': [
            {
                'name': author.name,
                'country': author.country,
                'books_count': getattr(author, 'books_count', 0),
                'total_pages': getattr(author, 'total_pages', 0),
                'avg_pages': round(getattr(author, 'avg_pages', 0) or 0, 0)
            }
            for author in top_authors
        ],
        
        # Reading challenges for overdue readers
        'overdue_readers_challenges': [
            {
                'reader_name': reader.name,
                'overdue_books': reader.overdue_books_count,
                'suggested_action': 'Вернуть книги' if reader.overdue_books_count > 0 else 'Активный читатель'
            }
            for reader in overdue_readers[:5]
        ],
        
        # Books availability summary
        'availability_summary': {},
        
        # Reading time calculations
        'reading_recommendations': {},
        
        'generated_at': datetime.now().isoformat()
    }
    
    # Calculate availability summary using reduce
    availability_data = [
        {
            'status': book.availability_status,
            'title': book.title,
            'author': book.author.name
        }
        for book in books_status
    ]
    
    # Count by status using reduce
    status_counts = reduce(
        lambda acc, book: {
            **acc,
            book['status']: acc.get(book['status'], 0) + 1
        },
        availability_data,
        {}
    )
    
    report_data['availability_summary'] = status_counts
    
    # Generate reading time recommendations
    all_books_for_reading = books_recent[:20]  # Take first 20 books
    reading_times = calculate_reading_time(all_books_for_reading)
    
    # Create reading plans using list comprehensions
    short_reads = [(title, time) for title, time in reading_times if time <= 5]
    medium_reads = [(title, time) for title, time in reading_times if 5 < time <= 10]
    long_reads = [(title, time) for title, time in reading_times if time > 10]
    
    report_data['reading_recommendations'] = {
        'short_books': {
            'count': len(short_reads),
            'total_time': sum(time for _, time in short_reads),
            'books': short_reads[:5]
        },
        'medium_books': {
            'count': len(medium_reads),
            'total_time': sum(time for _, time in medium_reads),
            'books': medium_reads[:3]
        },
        'long_books': {
            'count': len(long_reads),
            'total_time': sum(time for _, time in long_reads),
            'books': long_reads[:2]
        }
    }
    
    return report_data


def transform_for_api(queryset_data: QuerySet, fields: List[str]) -> List[Dict[str, Any]]:
    """
    Pure function: Transform QuerySet data for API response.
    
    Args:
        queryset_data: Django QuerySet
        fields: List of field names to include
    
    Returns:
        List of dictionaries with specified fields
    
    Demonstrates:
    - Generic transformation function
    - Dynamic field selection
    - Immutable processing
    """
    def extract_fields(obj):
        """Extract only requested fields from object"""
        result = {}
        for field in fields:
            if hasattr(obj, field):
                value = getattr(obj, field)
                # Handle callable methods
                if callable(value):
                    value = value()
                result[field] = value
        return result
    
    # Use map for transformation
    return list(map(extract_fields, queryset_data))


def calculate_library_metrics(books_data: List[Dict[str, Any]]) -> Dict[str, float]:
    """
    Pure function: Calculate various library metrics.
    
    Args:
        books_data: List of book data dictionaries
    
    Returns:
        Dictionary with calculated metrics
    
    Demonstrates:
    - reduce() for complex calculations
    - Mathematical operations
    - Statistical functions
    """
    if not books_data:
        return {}
    
    # Calculate total pages using reduce
    total_pages = reduce(
        lambda acc, book: acc + book['pages'],
        books_data,
        0
    )
    
    # Calculate average using map and sum
    page_counts = list(map(lambda book: book['pages'], books_data))
    avg_pages = sum(page_counts) / len(page_counts)
    
    # Calculate median (functional approach)
    sorted_pages = sorted(page_counts)
    n = len(sorted_pages)
    median_pages = (
        sorted_pages[n//2] if n % 2 == 1
        else (sorted_pages[n//2 - 1] + sorted_pages[n//2]) / 2
    )
    
    # Count by categories
    recent_count = len(list(filter(
        lambda book: book.get('is_recent', False),
        books_data
    )))
    
    classic_count = len(list(filter(
        lambda book: book.get('is_classic', False),
        books_data
    )))
    
    return {
        'total_pages': total_pages,
        'average_pages': round(avg_pages, 1),
        'median_pages': median_pages,
        'recent_books_ratio': round(recent_count / len(books_data), 2),
        'classic_books_ratio': round(classic_count / len(books_data), 2),
        'total_books': len(books_data)
    }
