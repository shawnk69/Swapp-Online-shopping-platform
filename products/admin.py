from django.contrib import admin

# Register your models here.
from .models import * 
# admin.site.register(Product)

class YourModelAdmin(admin.ModelAdmin): 
    list_display = [field.name for field in Product._meta.fields] 
    list_filter = ['name', 'category', 'price']

admin.site.register(Product, YourModelAdmin)

