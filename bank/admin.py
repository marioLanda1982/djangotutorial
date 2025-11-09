from django.contrib import admin
from .models import Client,CreditCard

# Register your models here.

@admin.register(Client)
class clientAdmin(admin.ModelAdmin):
    list_display = ("first_name", "last_name", "email", "phone_number", "id_number")
    search_fields = ("first_name", "last_name", "email", "id_number")
    list_filter = ("last_name",)
    ordering = ("last_name", "first_name")  




class CreditCardAdmin(admin.ModelAdmin):
    raw_id_fields = ('client',)  # Instead of a huge dropdown
    # or use autocomplete_fields
    # autocomplete_fields = ['client']

admin.site.register(CreditCard, CreditCardAdmin)