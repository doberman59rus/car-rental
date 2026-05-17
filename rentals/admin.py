from django.contrib import admin
from .models import Category, Branch, Car, Client, Rental, Payment, Insurance, Damage, Review


class RentalAdmin(admin.ModelAdmin):
    list_display = ('id', 'client', 'car', 'start_date', 'end_date', 'status')
    
    def save_model(self, request, obj, form, change):
        # Если аренда завершена или отменена — освобождаем авто
        if obj.status in ['completed', 'cancelled']:
            car = obj.car
            car.status = 'available'
            car.save()
        # Если аренда активна — помечаем авто как арендованный
        elif obj.status == 'active':
            car = obj.car
            car.status = 'rented'
            car.save()
        super().save_model(request, obj, form, change)


admin.site.register(Category)
admin.site.register(Branch)
admin.site.register(Car)
admin.site.register(Client)
admin.site.register(Rental, RentalAdmin)
admin.site.register(Payment)
admin.site.register(Insurance)
admin.site.register(Damage)
admin.site.register(Review)