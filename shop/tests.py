from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils import timezone
from shop.models import Product, Profile, Cart, CartItem, Order, OrderItem, Payment
from shop.forms import CheckoutForm, UserProfileUpdateForm, UserRegistrationForm


def date_of_birth_for_age(age):
    today = timezone.localdate()
    try:
        return today.replace(year=today.year - age)
    except ValueError:
        return today.replace(year=today.year - age, day=28)


def registration_data(username, date_of_birth):
    return {
        'full_name': 'New User',
        'username': username,
        'email': f'{username}@example.com',
        'phone': '9988776655',
        'date_of_birth': date_of_birth.isoformat(),
        'password': 'password123',
        'confirm_password': 'password123',
    }


class MilletMartEndToEndTests(TestCase):
    """
    Comprehensive test suite verifying both Customer shopping flow
    and Administrator management flow.
    """

    def setUp(self):
        self.client = Client()
        
        # Create an Admin user
        self.admin_user = User.objects.create_superuser(
            username='admin_test',
            email='admin@test.com',
            password='adminpassword123'
        )

        # Create a Customer user
        self.customer = User.objects.create_user(
            username='customer_test',
            email='customer@test.com',
            password='customerpassword123',
            first_name='Test Customer'
        )
        self.customer_profile, _ = Profile.objects.get_or_create(
            user=self.customer,
            defaults={
                'full_name': 'Test Customer',
                'phone': '9876543210',
                'address': '123 Healthy Street',
                'city': 'Bengaluru',
                'district': 'Bengaluru Urban',
                'pin_code': '560001'
            }
        )
        self.customer_profile.date_of_birth = date_of_birth_for_age(30)
        self.customer_profile.save(update_fields=['date_of_birth'])

        # Create Sample Products
        self.ragi = Product.objects.create(
            name='Ragi Powder',
            category='Millet Powder',
            description='Pure finger millet flour',
            ingredients='100% Sprouted Finger Millet',
            health_benefits='Rich in calcium and fiber',
            weight='500g',
            price=Decimal('180.00'),
            stock_quantity=25,
            minimum_stock=10,
            is_available=True
        )

        self.oats = Product.objects.create(
            name='Oats Powder',
            category='Grain Powder',
            description='Rolled oats powder',
            ingredients='100% Whole oats',
            health_benefits='Lowers cholesterol',
            weight='500g',
            price=Decimal('200.00'),
            stock_quantity=5,
            minimum_stock=10,
            is_available=True
        )

    # ==========================================
    # 1. CUSTOMER REGISTRATION & AUTHENTICATION
    # ==========================================
    def test_registration_form_displays_date_of_birth(self):
        response = self.client.get(reverse('register'))
        self.assertContains(response, 'Date of Birth')
        self.assertContains(response, 'id="reg_date_of_birth"')
        self.assertContains(response, 'type="date"')

    def test_user_registration_success(self):
        """Verify successful user registration and redirection to login."""
        date_of_birth = date_of_birth_for_age(30)
        response = self.client.post(
            reverse('register'),
            registration_data('newuser', date_of_birth)
        )
        self.assertRedirects(response, reverse('login'))
        self.assertTrue(User.objects.filter(username='newuser').exists())
        new_user = User.objects.get(username='newuser')
        self.assertEqual(new_user.profile.full_name, 'New User')
        self.assertEqual(new_user.profile.phone, '9988776655')
        self.assertEqual(new_user.profile.date_of_birth, date_of_birth)
        self.assertEqual(new_user.profile.address, '')

    def test_registration_password_mismatch(self):
        """Verify registration failure on password mismatch."""
        data = registration_data('mismatch', date_of_birth_for_age(30))
        data['full_name'] = 'Mismatch User'
        data['confirm_password'] = 'differentpassword'
        response = self.client.post(reverse('register'), data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='mismatch').exists())

    def test_registration_rejects_letters_in_mobile_number(self):
        data = registration_data('newuser', date_of_birth_for_age(30))
        data['phone'] = '98765abc10'
        form = UserRegistrationForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn('phone', form.errors)

    def test_registration_accepts_age_range_boundaries(self):
        for age in (25, 40):
            with self.subTest(age=age):
                form = UserRegistrationForm(data=registration_data(
                    f'ageuser{age}',
                    date_of_birth_for_age(age)
                ))
                self.assertTrue(form.is_valid(), form.errors)

    def test_registration_rejects_users_outside_age_range(self):
        for age in (24, 41):
            with self.subTest(age=age):
                username = f'ageuser{age}'
                response = self.client.post(
                    reverse('register'),
                    registration_data(username, date_of_birth_for_age(age))
                )
                self.assertEqual(response.status_code, 200)
                self.assertContains(
                    response,
                    "You must be between 25 and 40 years old to register."
                )
                self.assertFalse(User.objects.filter(username=username).exists())

    def test_profile_rejects_letters_in_mobile_number(self):
        form = UserProfileUpdateForm(data={
            'full_name': 'Test Customer',
            'email': self.customer.email,
            'phone': '98765abc10',
            'address': '123 Healthy Street',
            'city': 'Bengaluru',
            'district': 'Bengaluru Urban',
            'pin_code': '560001',
        }, instance=self.customer_profile)

        self.assertFalse(form.is_valid())
        self.assertIn('phone', form.errors)

    def test_checkout_rejects_letters_in_mobile_number(self):
        form = CheckoutForm(data={
            'delivery_name': 'Test Customer',
            'phone': '98765abc10',
            'address': '123 Healthy Street',
            'city': 'Bengaluru',
            'district': 'Bengaluru Urban',
            'pin_code': '560001',
        })

        self.assertFalse(form.is_valid())
        self.assertIn('phone', form.errors)

    def test_user_login_and_logout(self):
        """Verify user login and logout mechanics."""
        # Invalid login
        bad_login = self.client.post(reverse('login'), {
            'username': 'customer_test',
            'password': 'wrongpassword'
        })
        self.assertEqual(bad_login.status_code, 200)

        # Successful login
        good_login = self.client.post(reverse('login'), {
            'username': 'customer_test',
            'password': 'customerpassword123'
        })
        self.assertRedirects(good_login, reverse('dashboard'))

        # Logout
        logout_resp = self.client.get(reverse('logout'))
        self.assertRedirects(logout_resp, reverse('login'))

    def test_login_rejects_missing_or_ineligible_date_of_birth(self):
        for username, date_of_birth in (
            ('missing_dob', None),
            ('underage_user', date_of_birth_for_age(24)),
            ('overage_user', date_of_birth_for_age(41)),
        ):
            with self.subTest(username=username):
                user = User.objects.create_user(
                    username=username,
                    password='password123'
                )
                profile = user.profile
                profile.date_of_birth = date_of_birth
                profile.save(update_fields=['date_of_birth'])

                response = self.client.post(reverse('login'), {
                    'username': username,
                    'password': 'password123',
                })

                self.assertEqual(response.status_code, 200)
                self.assertContains(
                    response,
                    "Only users aged 25 to 40 can log in."
                )
                self.assertNotIn('_auth_user_id', self.client.session)

    # ==========================================
    # 2. PRODUCT BROWSING & CART OPERATIONS
    # ==========================================
    def test_dashboard_and_product_detail(self):
        """Verify customer dashboard and product detail page rendering."""
        self.client.login(username='customer_test', password='customerpassword123')
        
        # Dashboard
        dash_resp = self.client.get(reverse('dashboard'))
        self.assertEqual(dash_resp.status_code, 200)
        self.assertContains(dash_resp, 'Ragi Powder')

        # Detail
        detail_resp = self.client.get(reverse('product_detail', args=[self.ragi.id]))
        self.assertEqual(detail_resp.status_code, 200)
        self.assertContains(detail_resp, 'Rich in calcium and fiber')

    def test_cart_add_update_remove(self):
        """Verify adding to cart, stock bounds check, updating quantity, and removal."""
        self.client.login(username='customer_test', password='customerpassword123')

        # Add 2 units of Ragi Powder
        add_resp = self.client.post(reverse('add_to_cart', args=[self.ragi.id]), {'quantity': 2})
        self.assertRedirects(add_resp, reverse('cart'))

        cart = Cart.objects.get(user=self.customer)
        self.assertEqual(cart.total_items, 2)
        self.assertEqual(cart.total_price, Decimal('360.00'))

        # Add more than available stock for Oats (stock is 5, requesting 10)
        overflow_resp = self.client.post(reverse('add_to_cart', args=[self.oats.id]), {'quantity': 10})
        # Should not add 10
        self.assertFalse(CartItem.objects.filter(cart=cart, product=self.oats).exists())

        # Update cart item quantity
        cart_item = CartItem.objects.get(cart=cart, product=self.ragi)
        self.client.post(reverse('update_cart', args=[cart_item.id]), {'quantity': 3})
        cart_item.refresh_from_db()
        self.assertEqual(cart_item.quantity, 3)

        # Remove item from cart
        self.client.post(reverse('remove_from_cart', args=[cart_item.id]))
        self.assertEqual(cart.items.count(), 0)

    # ==========================================
    # 3. COMPLETE CHECKOUT & PAYMENT FLOW
    # ==========================================
    def test_full_order_placement_flow(self):
        """
        Verify end-to-end purchasing:
        Add to cart -> Checkout -> Payment -> Order Creation -> Stock reduction -> Confirmation
        """
        self.client.login(username='customer_test', password='customerpassword123')

        # 1. Add 2 units of Ragi Powder (stock: 25 -> should become 23)
        self.client.post(reverse('add_to_cart', args=[self.ragi.id]), {'quantity': 2})

        # 2. Checkout GET
        checkout_page = self.client.get(reverse('checkout'))
        self.assertEqual(checkout_page.status_code, 200)

        # 3. Checkout POST (submit delivery details)
        checkout_post = self.client.post(reverse('checkout'), {
            'delivery_name': 'Test Customer',
            'phone': '9876543210',
            'address': '123 Healthy Street',
            'city': 'Bengaluru',
            'district': 'Bengaluru Urban',
            'pin_code': '560001'
        })
        self.assertRedirects(checkout_post, reverse('payment'))

        # 4. Payment GET & POST
        pay_page = self.client.get(reverse('payment'))
        self.assertEqual(pay_page.status_code, 200)

        pay_post = self.client.post(reverse('payment'), {
            'payment_method': 'UPI',
            'upi_id': 'test@okaxis'
        })
        
        # Verify order creation
        order = Order.objects.filter(user=self.customer).latest('id')
        self.assertRedirects(pay_post, reverse('order_confirmation', args=[order.id]))

        # Check stock deduction
        self.ragi.refresh_from_db()
        self.assertEqual(self.ragi.stock_quantity, 23)

        # Check order items
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(order.items.first().product_name, 'Ragi Powder')

        # Check payment record
        self.assertEqual(order.payment.payment_method, 'UPI')
        self.assertEqual(order.payment.payment_status, 'Completed')

        # Check cart cleared
        cart = Cart.objects.get(user=self.customer)
        self.assertEqual(cart.items.count(), 0)

        # 5. Order confirmation page
        conf_resp = self.client.get(reverse('order_confirmation', args=[order.id]))
        self.assertEqual(conf_resp.status_code, 200)
        self.assertContains(conf_resp, order.order_code)

        # 6. My Orders page
        orders_resp = self.client.get(reverse('my_orders'))
        self.assertEqual(orders_resp.status_code, 200)
        self.assertContains(orders_resp, order.order_code)

    # ==========================================
    # 4. ADMIN PANEL MANAGEMENT FLOW
    # ==========================================
    def test_admin_access_protection(self):
        """Ensure standard customers cannot access administrative endpoints."""
        self.client.login(username='customer_test', password='customerpassword123')
        resp = self.client.get(reverse('admin_dashboard'))
        self.assertRedirects(resp, reverse('admin_login'))

    def test_admin_dashboard_and_products(self):
        """Verify admin login, dashboard KPIs, and product CRUD."""
        self.client.login(username='admin_test', password='adminpassword123')

        # Admin Dashboard
        dash_resp = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(dash_resp.status_code, 200)
        self.assertContains(dash_resp, 'Admin Dashboard')

        # Add new product
        add_prod = self.client.post(reverse('admin_product_add'), {
            'name': 'Barley Powder',
            'category': 'Grain Powder',
            'description': 'Pure roasted barley powder',
            'ingredients': '100% Roasted Barley',
            'health_benefits': 'Cools system, digestive tonic',
            'weight': '500g',
            'price': '160.00',
            'stock_quantity': 30,
            'minimum_stock': 10,
            'is_available': True
        })
        self.assertRedirects(add_prod, reverse('admin_products'))
        self.assertTrue(Product.objects.filter(name='Barley Powder').exists())

        # Toggle availability
        barley = Product.objects.get(name='Barley Powder')
        self.client.post(reverse('admin_product_toggle', args=[barley.id]))
        barley.refresh_from_db()
        self.assertFalse(barley.is_available)

        # Delete product
        delete_prod = self.client.post(
            reverse('admin_product_delete', args=[barley.id])
        )
        self.assertRedirects(delete_prod, reverse('admin_products'))
        self.assertFalse(Product.objects.filter(id=barley.id).exists())

    def test_admin_stock_adjustment(self):
        """Verify quick stock increase, decrease, and set quantity."""
        self.client.login(username='admin_test', password='adminpassword123')

        # Increase stock by 5
        self.client.post(reverse('admin_stock'), {
            'product_id': self.ragi.id,
            'action': 'increase',
            'amount': 5
        })
        self.ragi.refresh_from_db()
        self.assertEqual(self.ragi.stock_quantity, 30)

        # Set stock directly to 45
        self.client.post(reverse('admin_stock'), {
            'product_id': self.ragi.id,
            'action': 'set',
            'quantity': 45
        })
        self.ragi.refresh_from_db()
        self.assertEqual(self.ragi.stock_quantity, 45)

    def test_admin_order_status_update(self):
        """Verify admin can advance order lifecycle status."""
        self.client.login(username='admin_test', password='adminpassword123')

        order = Order.objects.create(
            user=self.customer,
            total_amount=Decimal('180.00'),
            delivery_charge=Decimal('0.00'),
            grand_total=Decimal('180.00'),
            delivery_name='Customer Name',
            phone='9876543210',
            address='Address',
            city='City',
            district='District',
            pin_code='560001',
            order_status='Confirmed'
        )

        # Advance status to Shipped
        self.client.post(reverse('admin_orders'), {
            'order_id': order.id,
            'order_status': 'Shipped'
        })
        order.refresh_from_db()
        self.assertEqual(order.order_status, 'Shipped')

        # Advance status to Delivered
        self.client.post(reverse('admin_orders'), {
            'order_id': order.id,
            'order_status': 'Delivered'
        })
        order.refresh_from_db()
        self.assertEqual(order.order_status, 'Delivered')
