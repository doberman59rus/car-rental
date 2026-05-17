from django.db import models
from django.contrib.auth.models import User
import os


class Category(models.Model):
    """Категория автомобиля"""
    name = models.CharField(max_length=100, verbose_name="Название")
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена за день")

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self):
        return self.name


class Branch(models.Model):
    """Филиал"""
    city = models.CharField(max_length=100, verbose_name="Город")
    address = models.CharField(max_length=255, verbose_name="Адрес")
    phone = models.CharField(max_length=20, verbose_name="Телефон")

    class Meta:
        verbose_name = "Филиал"
        verbose_name_plural = "Филиалы"

    def __str__(self):
        return f"{self.city}, {self.address}"


class Car(models.Model):
    """Автомобиль"""
    STATUS_CHOICES = [
        ('available', 'Доступен'),
        ('rented', 'Арендован'),
        ('maintenance', 'На обслуживании'),
    ]

    brand = models.CharField(max_length=100, verbose_name="Марка")
    model = models.CharField(max_length=100, verbose_name="Модель")
    year = models.IntegerField(verbose_name="Год выпуска")
    license_plate = models.CharField(max_length=20, unique=True, verbose_name="Госномер")
    vin = models.CharField(max_length=17, unique=True, verbose_name="VIN-код")
    color = models.CharField(max_length=50, verbose_name="Цвет")
    mileage = models.IntegerField(verbose_name="Пробег (км)")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available', verbose_name="Статус")
    image = models.ImageField(upload_to='cars/', blank=True, null=True, verbose_name="Фотография")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, verbose_name="Категория")
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, verbose_name="Филиал")

    class Meta:
        verbose_name = "Автомобиль"
        verbose_name_plural = "Автомобили"

    def __str__(self):
        return f"{self.brand} {self.model} ({self.license_plate})"


class Client(models.Model):
    """Клиент"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    phone = models.CharField(max_length=20, verbose_name="Телефон")
    passport = models.CharField(max_length=20, unique=True, verbose_name="Паспорт")
    driving_experience = models.IntegerField(verbose_name="Водительский стаж (лет)")

    class Meta:
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"

    def __str__(self):
        return f"{self.user.last_name} {self.user.first_name}"


class Rental(models.Model):
    """Аренда"""
    STATUS_CHOICES = [
        ('active', 'Активна'),
        ('completed', 'Завершена'),
        ('cancelled', 'Отменена'),
    ]

    client = models.ForeignKey(Client, on_delete=models.PROTECT, verbose_name="Клиент")
    car = models.ForeignKey(Car, on_delete=models.PROTECT, verbose_name="Автомобиль")
    start_date = models.DateTimeField(verbose_name="Дата начала")
    end_date = models.DateTimeField(verbose_name="Дата окончания")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active', verbose_name="Статус")

    class Meta:
        verbose_name = "Аренда"
        verbose_name_plural = "Аренды"

    def __str__(self):
        return f"Аренда №{self.id} — {self.client}"


class Payment(models.Model):
    """Платёж"""
    METHOD_CHOICES = [
        ('cash', 'Наличные'),
        ('card', 'Банковская карта'),
        ('online', 'Онлайн'),
    ]

    STATUS_CHOICES = [
        ('paid', 'Оплачено'),
        ('pending', 'Ожидает'),
        ('refunded', 'Возврат'),
    ]

    rental = models.OneToOneField(Rental, on_delete=models.PROTECT, verbose_name="Аренда")
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Сумма")
    payment_date = models.DateTimeField(auto_now_add=True, verbose_name="Дата платежа")
    method = models.CharField(max_length=20, choices=METHOD_CHOICES, verbose_name="Способ оплаты")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Статус")

    class Meta:
        verbose_name = "Платёж"
        verbose_name_plural = "Платежи"

    def __str__(self):
        return f"Платёж №{self.id} — {self.amount} руб."


class Insurance(models.Model):
    """Страховка"""
    TYPE_CHOICES = [
        ('osago', 'ОСАГО'),
        ('kasko', 'КАСКО'),
        ('full', 'Полное покрытие'),
    ]

    rental = models.OneToOneField(Rental, on_delete=models.PROTECT, verbose_name="Аренда")
    insurance_type = models.CharField(max_length=20, choices=TYPE_CHOICES, verbose_name="Тип страховки")
    coverage_amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Сумма покрытия")
    cost = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Стоимость")

    class Meta:
        verbose_name = "Страховка"
        verbose_name_plural = "Страховки"

    def __str__(self):
        return f"Страховка №{self.id} — {self.insurance_type}"


class Damage(models.Model):
    """Повреждения"""
    rental = models.ForeignKey(Rental, on_delete=models.PROTECT, verbose_name="Аренда")
    description = models.TextField(verbose_name="Описание")
    repair_cost = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Стоимость ремонта")
    reported_date = models.DateTimeField(auto_now_add=True, verbose_name="Дата фиксации")

    class Meta:
        verbose_name = "Повреждение"
        verbose_name_plural = "Повреждения"

    def __str__(self):
        return f"Повреждение №{self.id} — {self.repair_cost} руб."


class Review(models.Model):
    """Отзыв"""
    client = models.ForeignKey(Client, on_delete=models.CASCADE, verbose_name="Клиент")
    car = models.ForeignKey(Car, on_delete=models.CASCADE, verbose_name="Автомобиль")
    rating = models.IntegerField(verbose_name="Оценка (1-5)")
    comment = models.TextField(blank=True, null=True, verbose_name="Комментарий")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата")

    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"

    def __str__(self):
        return f"Отзыв от {self.client} — {self.rating}/5"