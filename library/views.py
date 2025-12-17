"""
Library API Views - ModelViewSet and API Endpoints

This module provides declarative API views using Django REST Framework:
- ModelViewSet for CRUD operations
- Custom actions for specific business logic
- Permission classes for security
- Response formatting
"""

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from django.db import transaction
from django.utils import timezone
from datetime import datetime, timedelta

from .models import Author, Book, Reader, BookLoan
from .serializers import (
    AuthorSerializer, BookSerializer, ReaderSerializer, 
    BookLoanSerializer, BookLoanCreateSerializer, BookLoanReturnSerializer,
    LibraryStatisticsSerializer, ReadingTimeSerializer
)
from .services.library_queries import (
    get_books_after_2010_with_many_pages,
    get_book_count_per_author,
    get_top_5_popular_authors_by_pages,
    get_overdue_readers,
    get_books_with_availability_status,
    get_library_statistics
)
from .services.data_processors import get_report_data


class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Custom permission to allow read access to all, 
    but write access only to admin users.
    """
    
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_staff


class BookLoanViewSet(viewsets.ModelViewSet):
    """
    ModelViewSet for BookLoan with declarative business logic.
    
    Demonstrates:
    - Custom actions for loan creation and return
    - Permission classes
    - Business logic in API layer
    - Declarative error handling
    """
    
    queryset = BookLoan.objects.select_related('book__author', 'reader').all()
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['book', 'reader', 'return_date']
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action"""
        if self.action == 'create':
            return BookLoanCreateSerializer
        elif self.action == 'return_book':
            return BookLoanReturnSerializer
        return BookLoanSerializer
    
    def get_queryset(self):
        """Custom queryset with optimization"""
        queryset = super().get_queryset()
        
        # Add filtering for active loans
        status_filter = self.request.query_params.get('status')
        if status_filter == 'active':
            queryset = queryset.filter(return_date__isnull=True)
        elif status_filter == 'overdue':
            queryset = queryset.filter(
                return_date__isnull=True,
                due_date__lt=timezone.now()
            )
        elif status_filter == 'returned':
            queryset = queryset.filter(return_date__isnull=False)
        
        return queryset
    
    @action(detail=False, methods=['post'], permission_classes=[IsAdminOrReadOnly])
    def loan_book(self, request):
        """
        Declarative action for creating new loans.
        
        POST /api/bookloans/loan_book/
        """
        serializer = BookLoanCreateSerializer(data=request.data)
        if serializer.is_valid():
            try:
                with transaction.atomic():
                    loan = serializer.save()
                    
                    # Return detailed response
                    response_serializer = BookLoanSerializer(loan)
                    return Response({
                        'message': 'Книга успешно выдана',
                        'loan': response_serializer.data
                    }, status=status.HTTP_201_CREATED)
                    
            except Exception as e:
                return Response({
                    'error': str(e)
                }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAdminOrReadOnly])
    def return_book(self, request, pk=None):
        """
        Declarative action for returning books.
        
        POST /api/bookloans/{id}/return_book/
        """
        loan = self.get_object()
        
        if loan.return_date:
            return Response({
                'error': 'Книга уже была возвращена'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = BookLoanReturnSerializer(loan, data=request.data, partial=True)
        if serializer.is_valid():
            loan.mark_returned()
            
            # Add any notes from the request
            if 'notes' in request.data:
                loan.notes = request.data['notes']
                loan.save()
            
            response_serializer = BookLoanSerializer(loan)
            return Response({
                'message': 'Книга успешно возвращена',
                'loan': response_serializer.data
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def overdue(self, request):
        """
        Get all overdue loans using declarative query.
        
        GET /api/bookloans/overdue/
        """
        overdue_loans = BookLoan.objects.filter(
            return_date__isnull=True,
            due_date__lt=timezone.now()
        ).select_related('book__author', 'reader')
        
        serializer = BookLoanSerializer(overdue_loans, many=True)
        return Response({
            'count': overdue_loans.count(),
            'results': serializer.data
        })


class AuthorViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Author model with custom actions.
    """
    
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['country']
    search_fields = ['name']
    
    @action(detail=False, methods=['get'])
    def top_authors(self, request):
        """
        Get top authors by total pages using declarative query.
        
        GET /api/authors/top_authors/
        """
        top_authors = get_top_5_popular_authors_by_pages()
        serializer = AuthorSerializer(top_authors, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def with_statistics(self, request):
        """
        Get authors with book statistics using declarative query.
        
        GET /api/authors/with_statistics/
        """
        authors_stats = get_book_count_per_author()
        serializer = AuthorSerializer(authors_stats, many=True)
        return Response(serializer.data)


class BookViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Book model with custom actions.
    """
    
    queryset = Book.objects.select_related('author').all()
    serializer_class = BookSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['author', 'genre', 'publication_year']
    search_fields = ['title', 'author__name']
    
    @action(detail=False, methods=['get'])
    def recent_popular(self, request):
        """
        Get recent books (>2010) with many pages using declarative query.
        
        GET /api/books/recent_popular/
        """
        books = get_books_after_2010_with_many_pages()
        serializer = BookSerializer(books, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def with_availability_status(self, request):
        """
        Get books with availability status using declarative Case/When.
        
        GET /api/books/with_availability_status/
        """
        books_with_status = get_books_with_availability_status()
        serializer = BookSerializer(books_with_status, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def available(self, request):
        """
        Get available books using custom manager method.
        
        GET /api/books/available/
        """
        available_books = Book.objects.available_books()
        serializer = BookSerializer(available_books, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def calculate_reading_time(self, request):
        """
        Calculate reading time for selected books.
        
        POST /api/books/calculate_reading_time/
        """
        serializer = ReadingTimeSerializer(data=request.data)
        if serializer.is_valid():
            result = serializer.create(serializer.validated_data)
            return Response(result)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ReaderViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Reader model with custom actions.
    """
    
    queryset = Reader.objects.all()
    serializer_class = ReaderSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_active']
    search_fields = ['name', 'email']
    
    @action(detail=False, methods=['get'])
    def overdue_readers(self, request):
        """
        Get readers with overdue books using declarative Q-objects.
        
        GET /api/readers/overdue_readers/
        """
        overdue_readers = get_overdue_readers()
        serializer = ReaderSerializer(overdue_readers, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def active_loans(self, request, pk=None):
        """
        Get active loans for specific reader.
        
        GET /api/readers/{id}/active_loans/
        """
        reader = self.get_object()
        active_loans = reader.bookloan_set.filter(return_date__isnull=True)
        serializer = BookLoanSerializer(active_loans, many=True)
        return Response(serializer.data)


class LibraryStatisticsView(APIView):
    """
    API View for library statistics using declarative queries.
    
    Demonstrates:
    - Custom APIView for non-CRUD operations
    - Complex data aggregation
    - Structured response format
    """
    
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    def get(self, request):
        """
        Get comprehensive library statistics.
        
        GET /api/statistics/
        """
        statistics = get_library_statistics()
        serializer = LibraryStatisticsSerializer(statistics)
        return Response(serializer.data)


class ReportDataView(APIView):
    """
    API View for report data using functional programming.
    
    Demonstrates:
    - Report generation using data processors
    - Complex data transformation
    - Business intelligence endpoints
    """
    
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    def get(self, request):
        """
        Get comprehensive report data.
        
        GET /api/reports/
        """
        report_data = get_report_data()
        return Response(report_data)


class HealthCheckView(APIView):
    """
    Simple health check endpoint.
    
    Demonstrates:
    - Basic APIView implementation
    - System status monitoring
    """
    
    permission_classes = [permissions.AllowAny]
    
    def get(self, request):
        """
        Health check endpoint.
        
        GET /api/health/
        """
        return Response({
            'status': 'healthy',
            'timestamp': timezone.now().isoformat(),
            'service': 'library_management_api'
        })


# Additional utility views
class BookSearchView(APIView):
    """
    Advanced book search with multiple criteria.
    
    Demonstrates:
    - Complex query parameter handling
    - Multiple filtering options
    - Pagination
    """
    
    permission_classes = [permissions.AllowAny]
    
    def get(self, request):
        """
        Search books with multiple criteria.
        
        GET /api/search/books/?genre=FIC&min_pages=200&author=Толстой
        """
        queryset = Book.objects.select_related('author').all()
        
        # Apply filters based on query parameters
        genre = request.query_params.get('genre')
        if genre:
            queryset = queryset.filter(genre=genre)
        
        min_pages = request.query_params.get('min_pages')
        if min_pages:
            try:
                queryset = queryset.filter(pages__gte=int(min_pages))
            except ValueError:
                pass
        
        author_name = request.query_params.get('author')
        if author_name:
            queryset = queryset.filter(author__name__icontains=author_name)
        
        year_from = request.query_params.get('year_from')
        year_to = request.query_params.get('year_to')
        if year_from:
            try:
                queryset = queryset.filter(publication_year__gte=int(year_from))
            except ValueError:
                pass
        if year_to:
            try:
                queryset = queryset.filter(publication_year__lte=int(year_to))
            except ValueError:
                pass
        
        # Pagination
        page = int(request.query_params.get('page', 1))
        per_page = min(int(request.query_params.get('per_page', 20)), 100)
        start = (page - 1) * per_page
        end = start + per_page
        
        total = queryset.count()
        books = queryset[start:end]
        
        serializer = BookSerializer(books, many=True)
        
        return Response({
            'total': total,
            'page': page,
            'per_page': per_page,
            'results': serializer.data
        })


class LoanAnalyticsView(APIView):
    """
    Analytics for loan patterns.
    
    Demonstrates:
    - Business intelligence queries
    - Time-based analytics
    - Data aggregation
    """
    
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    def get(self, request):
        """
        Get loan analytics for a time period.
        
        GET /api/analytics/loans/?start_date=2024-01-01&end_date=2024-12-31
        """
        from datetime import datetime
        from django.db.models import Count, Avg
        from django.utils import timezone
        
        # Parse date parameters
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if start_date:
            try:
                start_date = datetime.strptime(start_date, '%Y-%m-%d')
            except ValueError:
                return Response({'error': 'Invalid start_date format'}, status=400)
        else:
            start_date = timezone.now() - timedelta(days=30)  # Default: last 30 days
        
        if end_date:
            try:
                end_date = datetime.strptime(end_date, '%Y-%m-%d')
            except ValueError:
                return Response({'error': 'Invalid end_date format'}, status=400)
        else:
            end_date = timezone.now()
        
        # Get loan statistics
        loans_in_period = BookLoan.objects.filter(
            loan_date__date__gte=start_date.date(),
            loan_date__date__lte=end_date.date()
        )
        
        analytics = {
            'period': {
                'start_date': start_date.date().isoformat(),
                'end_date': end_date.date().isoformat()
            },
            'total_loans': loans_in_period.count(),
            'loans_by_status': {
                'active': loans_in_period.filter(return_date__isnull=True).count(),
                'returned': loans_in_period.filter(return_date__isnull=False).count(),
                'overdue': loans_in_period.filter(
                    return_date__isnull=True,
                    due_date__lt=timezone.now()
                ).count()
            },
            'popular_books': [],
            'active_readers': loans_in_period.filter(
                return_date__isnull=True
            ).values('reader').distinct().count()
        }
        
        # Get most popular books
        popular_books = (BookLoan.objects
                        .filter(
                            loan_date__date__gte=start_date.date(),
                            loan_date__date__lte=end_date.date()
                        )
                        .values('book__title', 'book__author__name')
                        .annotate(loan_count=Count('id'))
                        .order_by('-loan_count')[:5])
        
        analytics['popular_books'] = [
            {
                'title': book['book__title'],
                'author': book['book__author__name'],
                'loans': book['loan_count']
            }
            for book in popular_books
        ]
        
        return Response(analytics)
