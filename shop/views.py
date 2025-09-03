from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from .models import Product, Size, Brand, Material, Cart, CartItem
from decimal import Decimal


from django.db.models import Q

def index(request):
    products_list = Product.objects.all()

    # Filters
    query = request.GET.get('q')
    if query:
        products_list = products_list.filter(
            Q(name__icontains=query) |
            Q(brand__name__icontains=query) |
            Q(material__name__icontains=query)
        )

    size_ids = request.GET.getlist('size')
    brand_ids = request.GET.getlist('brand')
    material_ids = request.GET.getlist('material')
    price = request.GET.get('price')

    if size_ids:
        products_list = products_list.filter(sizes__id__in=size_ids).distinct()
    if brand_ids:
        products_list = products_list.filter(brand__id__in=brand_ids)
    if material_ids:
        products_list = products_list.filter(material__id__in=material_ids)
    if price:
        try:
            products_list = products_list.filter(price__lte=float(price))
        except ValueError:
            pass

    paginator = Paginator(products_list, 8)
    page_number = request.GET.get('page')
    products = paginator.get_page(page_number)

    context = {
        'products': products,
        'all_sizes': Size.objects.all(),
        'all_brands': Brand.objects.all(),
        'all_materials': Material.objects.all(),
        'selected_sizes': [int(i) for i in size_ids],        # <--- pass selected filters
        'selected_brands': [int(i) for i in brand_ids],
        'selected_materials': [int(i) for i in material_ids],
        'selected_price': price or '1500',
    }
    return render(request, 'index.html', context)



def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    sizes = product.sizes.all()
    context = {
        "product": product,
        "sizes": sizes,
    }
    return render(request, "product_detail.html", context)

def add_to_cart(request, product_id):
    if request.method == "POST":
        product = get_object_or_404(Product, id=product_id)
        size_id = request.POST.get("size")
        size = get_object_or_404(Size, id=size_id)

        cart, _ = Cart.objects.get_or_create(user=request.user)
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            size=size,
            defaults={"quantity": 1}
        )
        if not created:
            cart_item.quantity += 1
            cart_item.save()
        return redirect("cart_page")
    return redirect("product_detail", product_id=product_id)

def checkout(request):
    return render(request, 'checkout.html')


def cart_page(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_items = CartItem.objects.filter(cart=cart)

    subtotal = sum(item.product.price * item.quantity for item in cart_items)
    gst = subtotal * Decimal('0.18')   # ✅ Convert to Decimal
    total = subtotal + gst

    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'gst': gst,
        'total': total,
    }
    return render(request, 'cart_page.html', context)

def update_cart_quantity(request, item_id):
    if request.method == "POST":
        cart_item = get_object_or_404(CartItem, id=item_id)
        quantity = int(request.POST.get('quantity', 1))
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
        return redirect('cart_page')


def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id)
    cart_item.delete()
    return redirect('cart_page')

def checkout(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_items = CartItem.objects.filter(cart=cart)

    subtotal = sum(item.product.price * item.quantity for item in cart_items)
    gst = subtotal * Decimal('0.18')
    total = subtotal + gst

    context = {
        "cart_items": cart_items,
        "subtotal": subtotal,
        "gst": gst,
        "total": total,
    }
    return render(request, "checkout.html", context)


def payment_success(request):
    return render(request, "success.html")
