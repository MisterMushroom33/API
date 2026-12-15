from django.contrib.auth.models import User
from django.db import models


class Author(models.Model):
    first_name = models.CharField('Имя', max_length=100)
    last_name = models.CharField('Фамилия', max_length=100)
    country = models.CharField('Страна', max_length=100, blank=True)

    class Meta:
        verbose_name = 'Автор'
        verbose_name_plural = 'Авторы'
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f'{self.first_name} {self.last_name}'


class Genre(models.Model):
    name = models.CharField('Название', max_length=100, unique=True)
    description = models.TextField('Описание', blank=True)

    class Meta:
        verbose_name = 'Жанр'
        verbose_name_plural = 'Жанры'
        ordering = ['name']

    def __str__(self):
        return self.name


class Book(models.Model):
    title = models.CharField('Название', max_length=255)
    author = models.ForeignKey(Author, on_delete=models.CASCADE,
                               related_name='books', verbose_name='Автор')
    genre = models.ForeignKey(Genre, on_delete=models.PROTECT,
                              related_name='books', verbose_name='Жанр')
    isbn = models.CharField('ISBN', max_length=20, unique=True)
    price = models.DecimalField('Цена', max_digits=8, decimal_places=2)
    stock = models.PositiveIntegerField('Остаток на складе', default=0)
    published_year = models.PositiveIntegerField('Год издания')
    description = models.TextField('Описание', blank=True)

    class Meta:
        verbose_name = 'Книга'
        verbose_name_plural = 'Книги'
        ordering = ['title']

    def __str__(self):
        return self.title


class Order(models.Model):
    class Status(models.TextChoices):
        NEW = 'new', 'Новый'
        PAID = 'paid', 'Оплачен'
        SHIPPED = 'shipped', 'Отправлен'
        DONE = 'done', 'Выполнен'
        CANCELED = 'canceled', 'Отменён'

    user = models.ForeignKey(User, on_delete=models.CASCADE,
                             related_name='orders', verbose_name='Покупатель')
    status = models.CharField('Статус', max_length=20,
                              choices=Status.choices, default=Status.NEW)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-created_at']

    def __str__(self):
        return f'Заказ №{self.pk}'


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE,
                              related_name='items', verbose_name='Заказ')
    book = models.ForeignKey(Book, on_delete=models.PROTECT,
                             related_name='order_items', verbose_name='Книга')
    quantity = models.PositiveIntegerField('Количество', default=1)
    price = models.DecimalField('Цена на момент заказа', max_digits=8, decimal_places=2)

    class Meta:
        verbose_name = 'Позиция заказа'
        verbose_name_plural = 'Позиции заказа'
        ordering = ['id']

    def __str__(self):
        return f'{self.book} x {self.quantity}'