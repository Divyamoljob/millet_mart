from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST
from functools import wraps

from shop.models import Product, Order, OrderItem, Payment, Profile
from shop.forms import ProductAdminForm


def admin_required(view_func):
    """Decorator ensuring the current user is logged in as staff/admin."""
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_staff:
            messages.error(request, "Access denied. Please log in with administrator credentials.")
            return redirect('admin_login')
        return view_func(request, *args, **kwargs)
    return _wrapped_view


# ==========================================
# 1. ADMIN AUTHENTICATION
# ==========================================
def admin_login_view(request):
    """Dedicated login view for store administrators."""
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('admin_dashboard')

    if request.method == 'POST':
        identifier = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        username_to_auth = identifier
        if '@' in identifier:
            user_obj = User.objects.filter(email__iexact=identifier).first()
            if user_obj:
                username_to_auth = user_obj.username

        user = authenticate(request, username=username_to_auth, password=password)
        if user is not None:
            if user.is_staff:
                login(request, user)
                messages.success(request, f"Welcome to Millet Mart Admin Panel, {user.first_name or user.username}!")
                return redirect('admin_dashboard')
            else:
                messages.error(request, "You do not have administrative privileges to access this area.")
        else:
            messages.error(request, "Invalid administrator credentials.")

    return render(request, 'admin_panel/login.html')


def admin_logout_view(request):
    """Logs out admin and redirects to admin login."""
    logout(request)
    messages.success(request, "Administrator session ended.")
    return redirect('admin_login')


# ==========================================
# 2. ADMIN DASHBOARD
# ==========================================
@admin_required
def admin_dashboard_view(request):
    """
    Main Admin Dashboard displaying KPI statistics cards, low-stock alerts,
    and recent customer orders.
    """
    total_users = User.objects.filter(is_staff=False).count()
    total_products = Product.objects.count()
    available_stock = Product.objects.aggregate(total=Sum('stock_quantity'))['total'] or 0
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(order_status='Pending').count()
    completed_orders = Order.objects.filter(order_status__in=['Confirmed', 'Delivered']).count()
    
    total_sales = Order.objects.aggregate(total=Sum('grand_total'))['total'] or Decimal('0.00')

    # Recent 6 orders
    recent_orders = Order.objects.select_related('user').prefetch_related('items').order_by('-order_date')[:6]

    # Critical low stock items (<= minimum_stock)
    low_stock_products = Product.objects.filter(stock_quantity__lte=models_min_stock()).order_by('stock_quantity')[:5]

    context = {
        'total_users': total_users,
        'total_products': total_products,
        'available_stock': available_stock,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'completed_orders': completed_orders,
        'total_sales': total_sales,
        'recent_orders': recent_orders,
        'low_stock_products': low_stock_products,
    }
    return render(request, 'admin_panel/dashboard.html', context)


def models_min_stock():
    """Helper to get an expression for minimum stock comparison."""
    from django.db.models import F
    return F('minimum_stock')


# ==========================================
# 3. PRODUCT MANAGEMENT
# ==========================================
@admin_required
def admin_products_view(request):
    """Lists all products with add, edit, delete, and toggle controls."""
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip()

    products = Product.objects.all().order_by('-id')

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
    return render(request, 'admin_panel/products.html', context)


@admin_required
def admin_product_add_view(request):
    """Creates a new product record."""
    if request.method == 'POST':
        form = ProductAdminForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f"Product '{product.name}' added successfully!")
            return redirect('admin_products')
        else:
            messages.error(request, "Please correct the form errors.")
    else:
        form = ProductAdminForm()

    return render(request, 'admin_panel/product_form.html', {'form': form, 'title': 'Add New Product', 'action': 'Add'})


@admin_required
def admin_product_edit_view(request, product_id):
    """Edits an existing product."""
    product = get_object_or_404(Product, id=product_id)

    if request.method == 'POST':
        form = ProductAdminForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f"Product '{product.name}' updated successfully!")
            return redirect('admin_products')
        else:
            messages.error(request, "Please correct the form errors.")
    else:
        form = ProductAdminForm(instance=product)

    return render(request, 'admin_panel/product_form.html', {
        'form': form,
        'product': product,
        'title': f"Edit Product: {product.name}",
        'action': 'Update'
    })


@admin_required
@require_POST
def admin_product_delete_view(request, product_id):
    """Deletes a product record."""
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        name = product.name
        product.delete()
        messages.success(request, f"Product '{name}' was deleted successfully.")
    return redirect('admin_products')


@admin_required
def admin_product_toggle_view(request, product_id):
    """Toggles product availability status (Available / Disabled)."""
    product = get_object_or_404(Product, id=product_id)
    product.is_available = not product.is_available
    product.save()
    status_str = "Available" if product.is_available else "Hidden / Disabled"
    messages.info(request, f"Status for '{product.name}' set to {status_str}.")
    return redirect('admin_products')


# ==========================================
# 4. STOCK MANAGEMENT
# ==========================================
@admin_required
def admin_stock_view(request):
    """
    Dedicated stock management page. Allows updating inventory levels,
    quick stock adjustments, and viewing low/out of stock items.
    """
    filter_type = request.GET.get('filter', 'all')
    products = Product.objects.all().order_by('stock_quantity')

    if filter_type == 'low':
        products = [p for p in products if p.is_low_stock]
    elif filter_type == 'out':
        products = [p for p in products if p.is_out_of_stock]

    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        action = request.POST.get('action')
        product = get_object_or_404(Product, id=product_id)

        try:
            if action == 'increase':
                amount = int(request.POST.get('amount', 5))
                product.stock_quantity += amount
                messages.success(request, f"Increased stock for {product.name} by {amount} units.")
            elif action == 'decrease':
                amount = int(request.POST.get('amount', 5))
                product.stock_quantity = max(0, product.stock_quantity - amount)
                messages.success(request, f"Decreased stock for {product.name} by {amount} units.")
            elif action == 'set':
                quantity = int(request.POST.get('quantity', 0))
                product.stock_quantity = max(0, quantity)
                messages.success(request, f"Set stock for {product.name} to {product.stock_quantity} units.")
            product.save()
        except (ValueError, TypeError):
            messages.error(request, "Invalid quantity provided.")

        return redirect(f"{request.path}?filter={filter_type}")

    # Summary counts
    all_products = Product.objects.all()
    count_all = all_products.count()
    count_low = sum(1 for p in all_products if p.is_low_stock)
    count_out = sum(1 for p in all_products if p.is_out_of_stock)

    context = {
        'products': products,
        'filter_type': filter_type,
        'count_all': count_all,
        'count_low': count_low,
        'count_out': count_out,
    }
    return render(request, 'admin_panel/stock.html', context)


# ==========================================
# 5. USER MANAGEMENT
# ==========================================
@admin_required
def admin_users_view(request):
    """
    Admin user management: View registered customers, search,
    toggle active status, or delete accounts. Passwords are never displayed.
    """
    query = request.GET.get('q', '').strip()
    users = User.objects.filter(is_staff=False).select_related('profile').order_by('-date_joined')

    if query:
        users = users.filter(
            Q(username__icontains=query) |
            Q(email__icontains=query) |
            Q(first_name__icontains=query) |
            Q(profile__phone__icontains=query) |
            Q(profile__full_name__icontains=query)
        )

    if request.method == 'POST':
        action = request.POST.get('action')
        target_user_id = request.POST.get('user_id')
        target_user = get_object_or_404(User, id=target_user_id, is_staff=False)

        if action == 'toggle_status':
            target_user.is_active = not target_user.is_active
            target_user.save()
            status_text = "Activated" if target_user.is_active else "Deactivated"
            messages.info(request, f"User {target_user.username} has been {status_text}.")
        elif action == 'delete':
            target_user.delete()
            messages.success(request, f"User {target_user.username} was removed.")
        return redirect('admin_users')

    context = {
        'users': users,
        'query': query,
    }
    return render(request, 'admin_panel/users.html', context)


# ==========================================
# 6. ORDER MANAGEMENT
# ==========================================
@admin_required
def admin_orders_view(request):
    """
    View and manage customer orders, update delivery status,
    or cancel an order.
    """
    status_filter = request.GET.get('status', 'all')
    orders = Order.objects.select_related('user').prefetch_related('items', 'payment').order_by('-order_date')

    if status_filter and status_filter != 'all':
        orders = orders.filter(order_status=status_filter)

    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        new_status = request.POST.get('order_status')
        order = get_object_or_404(Order, id=order_id)

        valid_statuses = ['Pending', 'Confirmed', 'Processing', 'Shipped', 'Delivered', 'Cancelled']
        if new_status in valid_statuses:
            # If status changes to Cancelled and was not previously Cancelled, optionally restore stock
            if new_status == 'Cancelled' and order.order_status != 'Cancelled':
                for item in order.items.all():
                    if item.product:
                        item.product.stock_quantity += item.quantity
                        item.product.save()
                messages.info(request, f"Order #{order.order_code} cancelled and inventory restocked.")

            order.order_status = new_status
            order.save()
            messages.success(request, f"Order #{order.order_code} status updated to {new_status}.")
        else:
            messages.error(request, "Invalid status selected.")

        return redirect(f"{request.path}?status={status_filter}")

    context = {
        'orders': orders,
        'status_filter': status_filter,
        'status_choices': ['Pending', 'Confirmed', 'Processing', 'Shipped', 'Delivered', 'Cancelled'],
    }
    return render(request, 'admin_panel/orders.html', context)


@admin_required
def admin_order_detail_view(request, order_id):
    """Detailed view of an order for admin inspection."""
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'admin_panel/order_detail.html', {
        'order': order,
        'items': order.items.all(),
        'payment': getattr(order, 'payment', None),
        'status_choices': ['Pending', 'Confirmed', 'Processing', 'Shipped', 'Delivered', 'Cancelled'],
    })


# ==========================================
# 7. PAYMENT MANAGEMENT
# ==========================================
@admin_required
def admin_payments_view(request):
    """View all payment transactions with method and status filtering."""
    method_filter = request.GET.get('method', 'all')
    payments = Payment.objects.select_related('order', 'order__user').order_by('-payment_date')

    if method_filter and method_filter != 'all':
        payments = payments.filter(payment_method=method_filter)

    total_collected = Payment.objects.filter(payment_status='Completed').aggregate(total=Sum('amount'))['total'] or Decimal('0.00')

    context = {
        'payments': payments,
        'method_filter': method_filter,
        'total_collected': total_collected,
        'methods': ['Cash on Delivery', 'UPI', 'Credit/Debit Card'],
    }
    return render(request, 'admin_panel/payments.html', context)


# ==========================================
# 8. REPORTS
# ==========================================
@admin_required
def admin_reports_view(request):
    """
    Generates operational reports: Sales overview, best-selling products,
    stock alerts, and user counts with optional date filtering.
    """
    start_date_str = request.GET.get('start_date', '').strip()
    end_date_str = request.GET.get('end_date', '').strip()

    orders_query = Order.objects.all()

    if start_date_str:
        start_date = parse_date(start_date_str)
        if start_date:
            orders_query = orders_query.filter(order_date__date__gte=start_date)

    if end_date_str:
        end_date = parse_date(end_date_str)
        if end_date:
            orders_query = orders_query.filter(order_date__date__lte=end_date)

    total_sales = orders_query.aggregate(total=Sum('grand_total'))['total'] or Decimal('0.00')
    total_orders = orders_query.count()
    total_users = User.objects.filter(is_staff=False).count()

    # Best-selling products
    order_ids = orders_query.values_list('id', flat=True)
    best_sellers = (
        OrderItem.objects.filter(order_id__in=order_ids)
        .values('product_name')
        .annotate(
            total_qty=Sum('quantity'),
            total_revenue=Sum('subtotal')
        )
        .order_by('-total_qty')[:8]
    )

    # Low and out of stock lists
    all_products = Product.objects.all()
    low_stock_list = [p for p in all_products if p.is_low_stock]
    out_of_stock_list = [p for p in all_products if p.is_out_of_stock]

    context = {
        'total_sales': total_sales,
        'total_orders': total_orders,
        'total_users': total_users,
        'best_sellers': best_sellers,
        'low_stock_list': low_stock_list,
        'out_of_stock_list': out_of_stock_list,
        'start_date': start_date_str,
        'end_date': end_date_str,
    }
    return render(request, 'admin_panel/reports.html', context)
