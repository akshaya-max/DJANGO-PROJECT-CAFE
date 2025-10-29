from django.contrib import admin
from .models import Menu

class MenuAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'is_bestseller')  # show bestseller
    list_editable = ('is_bestseller',)  # make it editable directly
    list_filter = ('category', 'is_bestseller')  # filter by category and bestseller
    search_fields = ('name',)

admin.site.register(Menu, MenuAdmin)

