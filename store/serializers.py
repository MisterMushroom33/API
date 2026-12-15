from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers

from .models import Author, Genre, Book, Order, OrderItem


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password')

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ('id', 'first_name', 'last_name', 'country')


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ('id', 'name', 'description')


class BookSerializer(serializers.ModelSerializer):
    author_name = serializers.StringRelatedField(source='author', read_only=True)
    genre_name = serializers.StringRelatedField(source='genre', read_only=True)

    class Meta:
        model = Book
        fields = ('id', 'title', 'author', 'author_name', 'genre', 'genre_name',
                  'isbn', 'price', 'stock', 'published_year', 'description')


class OrderItemSerializer(serializers.ModelSerializer):
    book_title = serializers.StringRelatedField(source='book', read_only=True)

    class Meta:
        model = OrderItem
        fields = ('id', 'book', 'book_title', 'quantity', 'price')
        read_only_fields = ('price',)


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    user = serializers.ReadOnlyField(source='user.username')
    total = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ('id', 'user', 'status', 'created_at', 'items', 'total')
        read_only_fields = ('created_at',)

    def get_total(self, obj) -> str:
        return str(sum(i.price * i.quantity for i in obj.items.all()))

    def validate_items(self, value):
        if not value:
            raise serializers.ValidationError('Заказ должен содержать хотя бы одну позицию.')
        return value

    @transaction.atomic
    def create(self, validated_data):
        items_data = validated_data.pop('items')
        order = Order.objects.create(**validated_data)
        for item in items_data:
            book = Book.objects.select_for_update().get(pk=item['book'].pk)
            qty = item['quantity']
            if qty > book.stock:
                raise serializers.ValidationError(
                    f'Недостаточно книг «{book.title}» на складе (доступно: {book.stock}).'
                )
            OrderItem.objects.create(order=order, book=book, quantity=qty, price=book.price)
            book.stock -= qty
            book.save(update_fields=['stock'])
        return order

    def update(self, instance, validated_data):
        validated_data.pop('items', None)
        return super().update(instance, validated_data)