from django.contrib import admin
from .models import Order, OrderItem

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "status", "created_at", "updated_at", "total")
    list_filter = ("status", "created_at")
    search_fields = ("id", "user__username", "user__email")
    inlines = [OrderItemInline]