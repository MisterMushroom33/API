from rest_framework import viewsets, generics, filters
from rest_framework.permissions import AllowAny

from .models import Author, Genre, Book, Order
from .permissions import IsAdminOrReadOnly
from .serializers import (AuthorSerializer, GenreSerializer, BookSerializer,
                          OrderSerializer, RegisterSerializer)


class RegisterView(generics.CreateAPIView):
    """Регистрация нового пользователя."""
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
    authentication_classes = []


class AuthorViewSet(viewsets.ModelViewSet):
    """Просмотр открыт всем, изменение только администратору."""
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [filters.SearchFilter]
    search_fields = ['first_name', 'last_name', 'country']


class GenreViewSet(viewsets.ModelViewSet):
    """Просмотр открыт всем, изменение только администратору."""
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    permission_classes = [IsAdminOrReadOnly]


class BookViewSet(viewsets.ModelViewSet):
    """Каталог книг: просмотр открыт всем, изменение только администратору."""
    queryset = Book.objects.select_related('author', 'genre')
    serializer_class = BookSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'author__last_name', 'genre__name', 'isbn']
    ordering_fields = ['price', 'title', 'published_year']


class OrderViewSet(viewsets.ModelViewSet):
    """Заказы: только для авторизованных (глобальное правило IsAuthenticated)."""
    serializer_class = OrderSerializer

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Order.objects.none()
        qs = Order.objects.select_related('user').prefetch_related('items__book')
        if self.request.user.is_staff:
            return qs
        return qs.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)