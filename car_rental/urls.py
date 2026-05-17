from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from rentals import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('cars/', views.car_list, name='car_list'),
    path('cars/<int:car_id>/', views.car_detail, name='car_detail'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.update_profile, name='update_profile'),
    path('cars/<int:car_id>/rent/', views.create_rental, name='create_rental'),
    path('rentals/<int:rental_id>/cancel/', views.cancel_rental, name='cancel_rental'),
    path('cars/<int:car_id>/review/', views.add_review, name='add_review'),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.BASE_DIR / 'rentals' / 'static')
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)