from django.contrib import admin
from .models import Profile, Product, Cart, CartItem, Order, OrderItem, Payment

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'full_name', 'phone', 'city', 'district')
    search_fields = ('user__username', 'full_name', 'phone', 'email')

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'weight', 'stock_quantity', 'minimum_stock', 'is_available')
    list_filter = ('category', 'is_available')
    search_fields = ('name', 'description', 'ingredients')
    list_editable = ('price', 'stock_quantity', 'is_available')

class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at', 'total_items', 'total_price')
    inlines = [CartItemInline]

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'order_code', 'user', 'delivery_name', 'grand_total', 'order_status', 'order_date')
    list_filter = ('order_status', 'order_date')
    search_fields = ('id', 'delivery_name', 'phone', 'user__username')
    inlines = [OrderItemInline]

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'payment_method', 'amount', 'payment_status', 'payment_date', 'transaction_reference')
    list_filter = ('payment_method', 'payment_status')
    search_fields = ('order__id', 'transaction_reference')
