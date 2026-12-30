from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import CheckoutForm, NewsletterSubscriptionForm, RegisterForm
from .models import NewsletterSubscription, Order, OrderItem, Product

DELIVERY_FREE_THRESHOLD = Decimal("2500.00")
DELIVERY_FEE = Decimal("99.00")


def delivery_charge(subtotal):
    return Decimal("0.00") if subtotal >= DELIVERY_FREE_THRESHOLD else DELIVERY_FEE

def cart_count(request):
    return sum(int(q) for q in request.session.get("cart", {}).values())

def base_context(request):
    return {"cart_count": cart_count(request)}

def home(request):
    products = Product.objects.filter(featured=True)[:4]
    if not products:
        products = Product.objects.all()[:4]
    context = base_context(request)
    context["products"] = products
    context["product_count"] = Product.objects.count()
    return render(request, "store/home.html", context)

def product_list(request):
    products = Product.objects.all()
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "").strip()
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query) | Q(category__icontains=query))
    if category:
        products = products.filter(category__iexact=category)
    categories = Product.objects.order_by("category").values_list("category", flat=True).distinct()
    context = base_context(request)
    context.update(products=products, categories=categories, query=query, selected_category=category)
    return render(request, "store/product_list.html", context)

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    related = Product.objects.filter(category=product.category).exclude(pk=product.pk)[:3]
    context = base_context(request)
    context.update(product=product, related=related)
    return render(request, "store/product_detail.html", context)

def cart_detail(request):
    cart = request.session.get("cart", {})
    items, total = [], Decimal("0.00")
    for product_id, raw_quantity in cart.items():
        try:
            product = Product.objects.get(pk=product_id)
            quantity = min(max(int(raw_quantity), 1), product.stock)
        except (Product.DoesNotExist, TypeError, ValueError):
            continue
        subtotal = product.price * quantity
        items.append({"product": product, "quantity": quantity, "subtotal": subtotal})
        total += subtotal
    charge = delivery_charge(total) if items else Decimal("0.00")
    context = base_context(request)
    context.update(items=items, subtotal=total, delivery_charge=charge, total=total + charge)
    return render(request, "store/cart.html", context)

@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    cart = request.session.get("cart", {})
    try:
        requested = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        requested = 1
    try:
        current = int(cart.get(str(product_id), 0))
    except (TypeError, ValueError):
        current = 0
    qty = min(current + max(requested, 1), product.stock)
    if product.stock < 1:
        messages.error(request, "That item is currently out of stock.")
    else:
        cart[str(product_id)] = max(1, qty)
        request.session["cart"] = cart
        messages.success(request, f"{product.name} added to your bag.")
    return redirect(request.POST.get("next") or "cart")

@require_POST
def cart_update(request, product_id):
    cart = request.session.get("cart", {})
    if str(product_id) in cart:
        try:
            quantity = int(request.POST.get("quantity", 1))
        except ValueError:
            quantity = 1
        product = get_object_or_404(Product, pk=product_id)
        if quantity <= 0:
            cart.pop(str(product_id))
        else:
            cart[str(product_id)] = min(quantity, product.stock)
        request.session["cart"] = cart
    return redirect("cart")

@require_POST
def cart_remove(request, product_id):
    cart = request.session.get("cart", {})
    cart.pop(str(product_id), None)
    request.session["cart"] = cart
    messages.info(request, "Item removed from your bag.")
    return redirect("cart")

@login_required
def checkout(request):
    cart = request.session.get("cart", {})
    available = []
    total = Decimal("0.00")
    for product_id, raw_quantity in cart.items():
        try:
            product = Product.objects.get(pk=product_id)
            quantity = int(raw_quantity)
            if quantity > 0 and product.stock >= quantity:
                available.append((product, quantity))
                total += product.price * quantity
            else:
                messages.error(request, f"Please update the quantity for {product.name}; stock changed.")
        except (Product.DoesNotExist, TypeError, ValueError):
            continue
    if not available:
        messages.error(request, "Your bag is empty or items are no longer available.")
        return redirect("cart")
    charge = delivery_charge(total)
    order_total = total + charge
    initial = {"full_name": request.user.get_full_name() or request.user.username, "email": request.user.email}
    form = CheckoutForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            locked_products = []
            for product, quantity in available:
                locked = Product.objects.select_for_update().get(pk=product.pk)
                if locked.stock < quantity:
                    messages.error(request, f"{product.name} just sold out. Please review your bag.")
                    return redirect("cart")
                locked_products.append((locked, quantity))
            order = Order.objects.create(
                user=request.user,
                delivery_charge=charge,
                total=order_total,
                **form.cleaned_data,
            )
            for locked, quantity in locked_products:
                locked.stock -= quantity
                locked.save(update_fields=["stock"])
                OrderItem.objects.create(order=order, product=locked, product_name=locked.name, unit_price=locked.price, quantity=quantity)
        request.session["cart"] = {}
        messages.success(request, f"Order #{order.pk} placed. Thanks for shopping with us!")
        return redirect("order_history")
    context = base_context(request)
    context.update(
        form=form,
        items=[{"product": p, "quantity": q, "subtotal": p.price * q} for p, q in available],
        subtotal=total,
        delivery_charge=charge,
        total=order_total,
    )
    return render(request, "store/checkout.html", context)


@require_POST
def newsletter_subscribe(request):
    form = NewsletterSubscriptionForm(request.POST)
    if form.is_valid():
        _, created = NewsletterSubscription.objects.get_or_create(email=form.cleaned_data["email"])
        if created:
            messages.success(request, "Thanks for subscribing. Good finds are on their way.")
        else:
            messages.info(request, "That email is already subscribed.")
    else:
        messages.error(request, "Enter a valid email address to subscribe.")
    return redirect("home")

@login_required
def order_history(request):
    context = base_context(request)
    context["orders"] = request.user.orders.prefetch_related("items")
    return render(request, "store/orders.html", context)

def register(request):
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome in! Your account is ready.")
        return redirect("home")
    context = base_context(request)
    context["form"] = form
    return render(request, "store/register.html", context)
