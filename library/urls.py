"""
Library API URLs Configuration

This module demonstrates declarative URL routing:
- RESTful API structure
- ViewSet routing
- Custom action URLs
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    BookLoanViewSet, AuthorViewSet, BookViewSet, ReaderViewSet,
    LibraryStatisticsView, ReportDataView, HealthCheckView,
    BookSearchView, LoanAnalyticsView
)

# Create router and register ViewSets
router = DefaultRouter()
router.register(r'bookloans', BookLoanViewSet, basename='bookloan')
router.register(r'authors', AuthorViewSet, basename='author')
router.register(r'books', BookViewSet, basename='book')
router.register(r'readers', ReaderViewSet, basename='reader')

urlpatterns = [
    # API endpoints
    path('', include(router.urls)),
    
    # Custom API views
    path('statistics/', LibraryStatisticsView.as_view(), name='library-statistics'),
    path('reports/', ReportDataView.as_view(), name='library-reports'),
    path('health/', HealthCheckView.as_view(), name='health-check'),
    path('search/books/', BookSearchView.as_view(), name='book-search'),
    path('analytics/loans/', LoanAnalyticsView.as_view(), name='loan-analytics'),
]
