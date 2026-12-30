from django.contrib import admin
from .models import Product, Sale, SaleItem


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("id","name", "buying_price", "selling_price", "stock", "low_stock_limit")
    

class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 1


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ("date", "customer_name", "total", "amount_paid", "balance")
    inlines = [SaleItemInline]