from django.contrib import admin
from .models import Size, Brand, Material, Product, Cart, CartItem, Order


# Register simple models directly
admin.site.register(Size)
admin.site.register(Brand)
admin.site.register(Material)


# Customize Product admin
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "brand", "material")   # columns in list view
    list_filter = ("brand", "material", "sizes")            # filters on right side
    search_fields = ("name",)                               # search box for product name
    filter_horizontal = ("sizes",)                          # nicer multi-select for sizes


# Show CartItems inline inside Cart
class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 1


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("user", "created_at", "subtotal", "gst", "total")
    inlines = [CartItemInline]


# Order with cart reference
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "status", "total", "created_at")
    list_filter = ("status", "created_at")
