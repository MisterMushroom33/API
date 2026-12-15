from django.contrib import admin
from .models import Author, Genre, Book, Order, OrderItem

admin.site.register(Author)
admin.site.register(Genre)
admin.site.register(Book)
admin.site.register(Order)
admin.site.register(OrderItem)