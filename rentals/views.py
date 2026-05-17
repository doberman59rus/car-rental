from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from .models import Branch, Car, Insurance, Rental, Category, Client, Payment, Review, Damage
from django.contrib import messages
from django.db.models import Case, When, Value, CharField

def home(request):
    """Главная страница"""
    cars = Car.objects.filter(status='available').order_by('category__price_per_day')
    categories = Category.objects.all()
    branches = Branch.objects.all()
    
    category_id = request.GET.get('category')
    branch_id = request.GET.get('branch')
    
    if category_id:
        cars = cars.filter(category_id=category_id)
    if branch_id:
        cars = cars.filter(branch_id=branch_id)
    
    # Проверка профиля для уведомления
    profile_incomplete = False
    if request.user.is_authenticated:
        try:
            client = Client.objects.get(user=request.user)
            profile_incomplete = not all([
                client.user.first_name,
                client.user.last_name,
                client.user.email,
                client.phone,
                client.passport,
            ])
        except Client.DoesNotExist:
            profile_incomplete = True
    
    return render(request, 'rentals/home.html', {
        'cars': cars,
        'categories': categories,
        'branches': branches,
        'selected_category': category_id,
        'selected_branch': branch_id,
        'profile_incomplete': profile_incomplete,
    })


def car_list(request):
    """Каталог автомобилей"""
    cars = Car.objects.filter(status='available')
    categories = Category.objects.all()
    branches = Branch.objects.all()
    
    category_id = request.GET.get('category')
    branch_id = request.GET.get('branch')
    
    if category_id:
        cars = cars.filter(category_id=category_id)
    if branch_id:
        cars = cars.filter(branch_id=branch_id)
    
    # Проверка профиля для уведомления
    profile_incomplete = False
    if request.user.is_authenticated:
        try:
            client = Client.objects.get(user=request.user)
            profile_incomplete = not all([
                client.user.first_name,
                client.user.last_name,
                client.user.email,
                client.phone,
                client.passport,
            ])
        except Client.DoesNotExist:
            profile_incomplete = True
    
    return render(request, 'rentals/car_list.html', {
        'cars': cars,
        'categories': categories,
        'branches': branches,
        'selected_category': category_id,
        'selected_branch': branch_id,
        'profile_incomplete': profile_incomplete,
    })


def car_detail(request, car_id):
    """Страница автомобиля"""
    car = Car.objects.get(id=car_id)
    reviews = car.review_set.all().order_by('-created_at')
    
    profile_incomplete = False
    if request.user.is_authenticated:
        try:
            client = Client.objects.get(user=request.user)
            profile_incomplete = not all([
                client.user.first_name,
                client.user.last_name,
                client.user.email,
                client.phone,
                client.passport,
            ])
        except Client.DoesNotExist:
            profile_incomplete = True
    
    return render(request, 'rentals/car_detail.html', {
        'car': car,
        'reviews': reviews,
        'profile_incomplete': profile_incomplete,
    })


def register(request):
    """Регистрация"""
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно! Добро пожаловать!')
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'rentals/register.html', {'form': form})


def user_login(request):
    """Вход"""
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'rentals/login.html', {'form': form})

@login_required
def profile(request):
    """Личный кабинет клиента"""
    # Находим или создаём клиента
    client, created = Client.objects.get_or_create(
        user=request.user,
        defaults={'phone': '', 'passport': '', 'driving_experience': 0}
    )
    
    rentals = Rental.objects.filter(client=client).annotate(
        custom_order=Case(
            When(status='active', then=Value('0')),
            default=Value('1'),
            output_field=CharField(),
        )
    ).order_by('custom_order', '-start_date')
    
    return render(request, 'rentals/profile.html', {
        'client': client,
        'rentals': rentals,
    })


@login_required
def update_profile(request):
    """Редактирование профиля"""
    client, created = Client.objects.get_or_create(
        user=request.user,
        defaults={'phone': '', 'passport': '', 'driving_experience': 0}
    )
    
    if request.method == 'POST':
        # Обновляем User
        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name = request.POST.get('last_name', '')
        request.user.email = request.POST.get('email', '')
        request.user.save()
        
        # Обновляем Client
        client.phone = request.POST.get('phone', '')
        client.passport = request.POST.get('passport', '')
        exp = request.POST.get('driving_experience', '0')
        client.driving_experience = int(exp) if exp else 0
        client.save()
        messages.success(request, 'Профиль успешно обновлён!')
        
        return redirect('profile')
    
    return render(request, 'rentals/update_profile.html', {'client': client})

@login_required
def create_rental(request, car_id):
    """Оформление аренды"""
    car = Car.objects.get(id=car_id)
    client, created = Client.objects.get_or_create(
        user=request.user,
        defaults={'phone': '', 'passport': '', 'driving_experience': 0}
    )
    
    # Проверка заполненности профиля
    profile_complete = all([
        client.user.first_name,
        client.user.last_name,
        client.user.email,
        client.phone,
        client.passport,
    ])
    
    if not profile_complete:
        messages.warning(request, 'Перед оформлением аренды заполните все данные профиля!')
        return redirect('update_profile')
    
    if request.method == 'POST':
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        insurance_type = request.POST.get('insurance_type', 'osago')
        
        from datetime import datetime
        start = datetime.fromisoformat(start_date)
        end = datetime.fromisoformat(end_date)
        
        # Проверка: дата начала раньше сегодня
        now = datetime.now()
        if start < now:
            messages.error(request, 'Дата начала аренды не может быть раньше текущего времени!')
            return redirect('create_rental', car_id=car.id)
        
        # Проверка: конец раньше начала
        if end <= start:
            messages.error(request, 'Дата окончания должна быть позже даты начала!')
            return redirect('create_rental', car_id=car.id)
        
        days = max(1, (end - start).days)
        total_car = days * car.category.price_per_day
        
        # Стоимость страховки
        insurance_prices = {
            'osago': 2000,
            'kasko': 5000,
            'full': 8000,
        }
        insurance_cost = insurance_prices.get(insurance_type, 0)
        
        total = total_car + insurance_cost
        
        rental = Rental.objects.create(
            client=client,
            car=car,
            start_date=start_date,
            end_date=end_date,
            status='active'
        )
        
        car.status = 'rented'
        car.save()
        print(f"DEBUG: total_car={total_car}, insurance_cost={insurance_cost}, total={total}")
        Payment.objects.create(
            rental=rental,
            amount=total,
            method='online',
            status='pending'
        )
        
        # Создаём страховку
        Insurance.objects.create(
            rental=rental,
            insurance_type=insurance_type,
            coverage_amount=insurance_cost * 100,
            cost=insurance_cost
        )
        
        messages.success(request, f'Аренда оформлена! Сумма: {total} ₽')
        return redirect('profile')
    
    return render(request, 'rentals/create_rental.html', {
        'car': car,
    })

@login_required
def cancel_rental(request, rental_id):
    """Отмена аренды"""
    rental = Rental.objects.get(id=rental_id)
    
    if rental.client.user == request.user and rental.status == 'active':
        rental.status = 'cancelled'
        rental.save()
        rental.car.status = 'available'
        rental.car.save()
        messages.success(request, 'Аренда отменена.')
    
    return redirect('profile')

@login_required
def add_review(request, car_id):
    """Добавление отзыва"""
    car = Car.objects.get(id=car_id)
    client = Client.objects.get(user=request.user)
    
    has_rental = Rental.objects.filter(
        client=client, 
        car=car, 
        status='completed'
    ).exists()
    
    if request.method == 'POST' and has_rental:
        rating = request.POST.get('rating')
        comment = request.POST.get('comment', '')
        Review.objects.create(
            client=client,
            car=car,
            rating=int(rating),
            comment=comment
        )
        messages.success(request, 'Спасибо за отзыв!')
        return redirect('car_detail', car_id=car.id)
    
    return render(request, 'rentals/add_review.html', {
        'car': car,
        'has_rental': has_rental,
    })

def user_logout(request):
    """Выход"""
    logout(request)
    return redirect('home')