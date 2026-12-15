from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (AuthorViewSet, GenreViewSet, BookViewSet,
                    OrderViewSet, RegisterView)

router = DefaultRouter()
router.register('authors', AuthorViewSet)
router.register('genres', GenreViewSet)
router.register('books', BookViewSet)
router.register('orders', OrderViewSet, basename='order')

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('', include(router.urls)),
]