import uuid
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Q

from .models import (
    Profile, Product, Cart, CartItem, Order, OrderItem, Payment,
    is_registration_age_eligible,
)
from .forms import UserRegistrationForm, UserLoginForm, UserProfileUpdateForm, CheckoutForm


# ==========================================
# 1. USER REGISTRATION
# ==========================================
def register_view(request):
    """Handles new user registration with profile details."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    # 1. Create the Django auth user
                    user = User.objects.create_user(
                        username=form.cleaned_data['username'],
                        email=form.cleaned_data['email'],
                        password=form.cleaned_data['password'],
                        first_name=form.cleaned_data['full_name']
                    )

                    # 2. Update the automatically created Profile
                    profile, _ = Profile.objects.get_or_create(user=user)
                    profile.full_name = form.cleaned_data['full_name']
                    profile.phone = form.cleaned_data['phone']
                    profile.date_of_birth = form.cleaned_data['date_of_birth']
                    profile.save()

                    # 3. Ensure user Cart is created
                    Cart.objects.get_or_create(user=user)

                messages.success(request, "Registration successful! You can now log in.")
                return redirect('login')
            except Exception as e:
                messages.error(request, f"Error during registration: {str(e)}")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = UserRegistrationForm()

    return render(request, 'shop/register.html', {'form': form})


# ==========================================
# 2. USER LOGIN & LOGOUT
# ==========================================
def login_view(request):
    """User login supporting both Username and Email."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            identifier = form.cleaned_data['username'].strip()
            password = form.cleaned_data['password']

            # Check if identifier is an email address
            username_to_auth = identifier
            if '@' in identifier:
                user_obj = User.objects.filter(email__iexact=identifier).first()
                if user_obj:
                    username_to_auth = user_obj.username

            user = authenticate(request, username=username_to_auth, password=password)
            if user is not None:
                if user.is_active:
                    profile = Profile.objects.filter(user=user).only('date_of_birth').first()
                    if not profile or not is_registration_age_eligible(profile.date_of_birth):
                        messages.error(
                            request,
                            "Only users aged 25 to 40 can log in. Please contact support "
                            "if your date of birth needs updating."
                        )
                        return render(request, 'shop/login.html', {'form': form})

                    login(request, user)
                    messages.success(request, f"Welcome back, {user.first_name or user.username}!")
                    next_url = request.GET.get('next') or 'dashboard'
                    return redirect(next_url)
                else:
                    messages.error(request, "Your account has been deactivated. Please contact support.")
            else:
                messages.error(request, "Invalid username/email or password.")
        else:
            messages.error(request, "Please fill in all required fields.")
    else:
        form = UserLoginForm()

    return render(request, 'shop/login.html', {'form': form})


def logout_view(request):
    """Logs out the user and redirects to login."""
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('login')


# ==========================================
# 3. USER DASHBOARD
# ==========================================
@login_required
def dashboard_view(request):
    """
    Central hub for customer after login.
    Displays available products with stock, quantity selector, add to cart, and details.
    """
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip()

    products = Product.objects.filter(is_available=True)

    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(ingredients__icontains=query)
        )

    if category and category != 'All':
        products = products.filter(category=category)

    # Categories list for quick filtering
    categories = ['All', 'Millet Powder', 'Grain Powder', 'Blended Powder', 'Organic Special']

    context = {
        'products': products,
        'selected_category': category or 'All',
        'categories': categories,
        'query': query,
    }
    return render(request, 'shop/dashboard.html', context)


# ==========================================
# 4. PRODUCTS LIST & DETAIL
# ==========================================
def products_view(request):
    """Public/browse view of all products with search and category filter."""
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip()

    products = Product.objects.all()

    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(ingredients__icontains=query)
        )

    if category and category != 'All':
        products = products.filter(category=category)

    categories = ['All', 'Millet Powder', 'Grain Powder', 'Blended Powder', 'Organic Special']

    context = {
        'products': products,
        'selected_category': category or 'All',
        'categories': categories,
        'query': query,
    }
    return render(request, 'shop/products.html', context)


def product_detail_view(request, product_id):
    """Detailed view for a single healthy food product."""
    product = get_object_or_404(Product, id=product_id)
    related_products = Product.objects.filter(
        category=product.category, 
        is_available=True
    ).exclude(id=product.id)[:4]

    context = {
        'product': product,
        'related_products': related_products,
    }
    return render(request, 'shop/product_detail.html', context)


# ==========================================
# 5. SHOPPING CART MANAGEMENT
# ==========================================
@login_required
def cart_view(request):
    """Displays user's persistent cart items and totals."""
    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.select_related('product').all()

    subtotal = cart.total_price
    # Free delivery for orders above ₹500, else ₹40
    delivery_charge = Decimal('0.00') if subtotal >= 500 or subtotal == 0 else Decimal('40.00')
    grand_total = subtotal + delivery_charge

    context = {
        'cart': cart,
        'cart_items': cart_items,
        'subtotal': subtotal,
        'delivery_charge': delivery_charge,
        'grand_total': grand_total,
    }
    return render(request, 'shop/cart.html', context)


@login_required
def add_to_cart_view(request, product_id):
    """Adds a product to the user's cart with stock validation."""
    product = get_object_or_404(Product, id=product_id)

    # Validate product availability and stock
    if not product.is_available or product.stock_quantity <= 0:
        messages.error(request, f"Sorry, {product.name} is currently out of stock.")
        return redirect(request.META.get('HTTP_REFERER', 'dashboard'))

    try:
        qty = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        qty = 1

    if qty <= 0:
        qty = 1

    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)

    new_quantity = qty if created else (cart_item.quantity + qty)

    # Validate against available inventory
    if new_quantity > product.stock_quantity:
        messages.error(
            request, 
            f"Cannot add {new_quantity} units. Only {product.stock_quantity} units of {product.name} are available in stock."
        )
        if created:
            cart_item.delete()
        return redirect(request.META.get('HTTP_REFERER', 'cart'))

    cart_item.quantity = new_quantity
    cart_item.save()

    messages.success(request, f"Added {qty} x {product.name} to your cart.")
    return redirect('cart')


@login_required
def update_cart_view(request, item_id):
    """Updates item quantity in cart or removes if 0."""
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)

    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'increase':
            target_qty = cart_item.quantity + 1
        elif action == 'decrease':
            target_qty = cart_item.quantity - 1
        else:
            try:
                target_qty = int(request.POST.get('quantity', 1))
            except (ValueError, TypeError):
                target_qty = cart_item.quantity

        if target_qty <= 0:
            cart_item.delete()
            messages.info(request, f"Removed {cart_item.product.name} from your cart.")
        elif target_qty > cart_item.product.stock_quantity:
            messages.error(
                request, 
                f"Cannot update to {target_qty}. Only {cart_item.product.stock_quantity} available in stock."
            )
        else:
            cart_item.quantity = target_qty
            cart_item.save()
            messages.success(request, f"Updated quantity for {cart_item.product.name}.")

    return redirect('cart')


@login_required
def remove_from_cart_view(request, item_id):
    """Removes an item completely from the cart."""
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    product_name = cart_item.product.name
    cart_item.delete()
    messages.info(request, f"Removed {product_name} from your cart.")
    return redirect('cart')


# ==========================================
# 6. CHECKOUT PROCESS
# ==========================================
@login_required
def checkout_view(request):
    """Checkout page displaying delivery details form and order summary."""
    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.select_related('product').all()

    if not cart_items.exists():
        messages.warning(request, "Your cart is empty. Add products before proceeding to checkout.")
        return redirect('dashboard')

    # Verify inventory for each item
    for item in cart_items:
        if not item.product.is_available or item.product.stock_quantity < item.quantity:
            messages.error(
                request, 
                f"Stock issue: Only {item.product.stock_quantity} units of {item.product.name} available. Please update your cart."
            )
            return redirect('cart')

    subtotal = cart.total_price
    delivery_charge = Decimal('0.00') if subtotal >= 500 else Decimal('40.00')
    grand_total = subtotal + delivery_charge

    # Pre-fill delivery form from user's Profile
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # Store validated delivery details in session for payment step
            request.session['checkout_data'] = form.cleaned_data
            request.session['order_totals'] = {
                'subtotal': str(subtotal),
                'delivery_charge': str(delivery_charge),
                'grand_total': str(grand_total),
            }
            return redirect('payment')
        else:
            messages.error(request, "Please check the delivery form for errors.")
    else:
        initial_data = {
            'delivery_name': profile.full_name or request.user.get_full_name() or request.user.username,
            'phone': profile.phone,
            'address': profile.address,
            'city': profile.city,
            'district': profile.district,
            'pin_code': profile.pin_code,
        }
        form = CheckoutForm(initial=initial_data)

    context = {
        'form': form,
        'cart_items': cart_items,
        'subtotal': subtotal,
        'delivery_charge': delivery_charge,
        'grand_total': grand_total,
    }
    return render(request, 'shop/checkout.html', context)


# ==========================================
# 7. PAYMENT SIMULATION & ORDER CREATION
# ==========================================
@login_required
def payment_view(request):
    """
    Simulated payment page. Supports Cash on Delivery, UPI, and Credit/Debit Card.
    On confirmation, creates Order, OrderItems, Payment, decreases product stock, and clears Cart.
    """
    checkout_data = request.session.get('checkout_data')
    order_totals = request.session.get('order_totals')

    if not checkout_data or not order_totals:
        messages.warning(request, "Checkout session expired. Please proceed through checkout again.")
        return redirect('checkout')

    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.select_related('product').all()

    if not cart_items.exists():
        messages.warning(request, "Your cart is empty.")
        return redirect('dashboard')

    subtotal = Decimal(order_totals['subtotal'])
    delivery_charge = Decimal(order_totals['delivery_charge'])
    grand_total = Decimal(order_totals['grand_total'])

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        valid_methods = ['Cash on Delivery', 'UPI', 'Credit/Debit Card']

        if payment_method not in valid_methods:
            messages.error(request, "Please select a valid payment method.")
            return redirect('payment')

        # Additional simulated validation
        upi_id = request.POST.get('upi_id', '').strip()
        card_number = request.POST.get('card_number', '').strip()

        if payment_method == 'UPI' and not upi_id:
            messages.error(request, "Please provide a valid UPI ID (e.g. user@okaxis).")
            return redirect('payment')
        elif payment_method == 'Credit/Debit Card' and len(card_number.replace(' ', '')) < 12:
            messages.error(request, "Please enter a valid card number.")
            return redirect('payment')

        try:
            with transaction.atomic():
                # Step 1: Re-verify stock for all items under atomic transaction
                for item in cart_items:
                    # Select for update to prevent race conditions
                    product = Product.objects.select_for_update().get(id=item.product.id)
                    if product.stock_quantity < item.quantity:
                        raise ValueError(
                            f"Insufficient stock for {product.name}. Available: {product.stock_quantity}, In cart: {item.quantity}"
                        )

                # Step 2: Create the Order
                order = Order.objects.create(
                    user=request.user,
                    total_amount=subtotal,
                    delivery_charge=delivery_charge,
                    grand_total=grand_total,
                    delivery_name=checkout_data['delivery_name'],
                    phone=checkout_data['phone'],
                    address=checkout_data['address'],
                    city=checkout_data['city'],
                    district=checkout_data['district'],
                    pin_code=checkout_data['pin_code'],
                    order_status='Confirmed',
                )

                # Step 3: Create OrderItems and reduce stock
                for item in cart_items:
                    OrderItem.objects.create(
                        order=order,
                        product=item.product,
                        product_name=item.product.name,
                        quantity=item.quantity,
                        price=item.product.price,
                        subtotal=item.subtotal
                    )
                    # Deduct product stock
                    product = item.product
                    product.stock_quantity -= item.quantity
                    product.save()

                # Step 4: Create Payment record
                txn_ref = f"MMTXN{uuid.uuid4().hex[:8].upper()}"
                payment_status = 'Completed' if payment_method in ['UPI', 'Credit/Debit Card'] else 'Pending'

                Payment.objects.create(
                    order=order,
                    payment_method=payment_method,
                    amount=grand_total,
                    payment_status=payment_status,
                    transaction_reference=txn_ref
                )

                # Step 5: Clear user's shopping cart
                cart.items.all().delete()

                # Step 6: Clear session checkout temporary state
                request.session.pop('checkout_data', None)
                request.session.pop('order_totals', None)

            messages.success(request, f"Order #{order.order_code} placed successfully!")
            return redirect('order_confirmation', order_id=order.id)

        except ValueError as err:
            messages.error(request, str(err))
            return redirect('cart')
        except Exception as e:
            messages.error(request, f"An unexpected error occurred while placing your order: {str(e)}")
            return redirect('checkout')

    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'delivery_charge': delivery_charge,
        'grand_total': grand_total,
        'checkout_data': checkout_data,
    }
    return render(request, 'shop/payment.html', context)


# ==========================================
# 8. ORDER CONFIRMATION
# ==========================================
@login_required
def order_confirmation_view(request, order_id):
    """Displays successful order placement summary with order code and details."""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    context = {
        'order': order,
        'payment': getattr(order, 'payment', None),
        'items': order.items.all(),
    }
    return render(request, 'shop/order_confirmation.html', context)


# ==========================================
# 9. MY ORDERS & ORDER DETAIL
# ==========================================
@login_required
def my_orders_view(request):
    """Lists all past orders placed by the current user."""
    orders = Order.objects.filter(user=request.user).prefetch_related('items', 'payment').order_by('-order_date')
    return render(request, 'shop/my_orders.html', {'orders': orders})


@login_required
def order_detail_view(request, order_id):
    """Detailed view for a specific past order."""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'shop/order_detail.html', {
        'order': order,
        'items': order.items.all(),
        'payment': getattr(order, 'payment', None),
    })


# ==========================================
# 10. USER PROFILE
# ==========================================
@login_required
def profile_view(request):
    """Allows user to view and update contact & delivery address profile info."""
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = UserProfileUpdateForm(request.POST, instance=profile)
        if form.is_valid():
            # Also update user email & first name
            request.user.email = form.cleaned_data['email']
            request.user.first_name = form.cleaned_data['full_name']
            request.user.save()
            form.save()
            messages.success(request, "Your profile details have been updated successfully.")
            return redirect('profile')
        else:
            messages.error(request, "Please correct the errors in the form.")
    else:
        initial = {
            'full_name': profile.full_name or request.user.get_full_name() or request.user.username,
            'email': request.user.email,
            'phone': profile.phone,
            'address': profile.address,
            'city': profile.city,
            'district': profile.district,
            'pin_code': profile.pin_code,
        }
        form = UserProfileUpdateForm(instance=profile, initial=initial)

    recent_orders = Order.objects.filter(user=request.user).order_by('-order_date')[:3]

    context = {
        'form': form,
        'profile': profile,
        'recent_orders': recent_orders,
    }
    return render(request, 'shop/profile.html', context)
