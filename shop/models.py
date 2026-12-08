from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from decimal import Decimal

MINIMUM_REGISTRATION_AGE = 25
MAXIMUM_REGISTRATION_AGE = 40


def is_registration_age_eligible(date_of_birth, today=None):
    if date_of_birth is None:
        return False

    today = today or timezone.localdate()
    age = today.year - date_of_birth.year
    if (today.month, today.day) < (date_of_birth.month, date_of_birth.day):
        age -= 1
    return MINIMUM_REGISTRATION_AGE <= age <= MAXIMUM_REGISTRATION_AGE


# ==========================================
# 1. USER PROFILE MODEL
# ==========================================
class Profile(models.Model):
    """
    Extends the Django User model to store customer address and contact details.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    full_name = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=15, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    district = models.CharField(max_length=100, blank=True)
    pin_code = models.CharField(max_length=10, blank=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"


@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    """Automatically create or save Profile and Cart when a User is created."""
    if created:
        Profile.objects.create(user=instance, full_name=instance.get_full_name() or instance.username)
        Cart.objects.create(user=instance)
    else:
        if hasattr(instance, 'profile'):
            instance.profile.save()


# ==========================================
# 2. PRODUCT MODEL
# ==========================================
class Product(models.Model):
    """
    Stores details for healthy powdered food products.
    """
    CATEGORY_CHOICES = [
        ('Millet Powder', 'Millet Powder'),
        ('Grain Powder', 'Grain Powder'),
        ('Blended Powder', 'Blended Powder'),
        ('Organic Spices', 'Organic Spices'),
        ('Organic Special', 'Organic Special'),
    ]

    name = models.CharField(max_length=150)
    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES, default='Millet Powder')
    description = models.TextField()
    ingredients = models.TextField()
    health_benefits = models.TextField()
    weight = models.CharField(max_length=50, default='500g')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock_quantity = models.PositiveIntegerField(default=0)
    minimum_stock = models.PositiveIntegerField(default=10)
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-id']

    def __str__(self):
        return self.name

    @property
    def is_in_stock(self):
        return self.is_available and self.stock_quantity > 0

    @property
    def is_low_stock(self):
        return 0 < self.stock_quantity <= self.minimum_stock

    @property
    def is_out_of_stock(self):
        return self.stock_quantity == 0 or not self.is_available

    @property
    def stock_status(self):
        if not self.is_available or self.stock_quantity == 0:
            return 'Out of Stock'
        elif self.stock_quantity <= self.minimum_stock:
            return 'Low Stock'
        return 'Available'

    @property
    def image_url(self):
        """Returns the media URL for product image, falling back to default static image if missing."""
        if self.image:
            try:
                return f"{self.image.url}?v=20261126"
            except Exception:
                pass
        return '/static/images/products/default_product.jpg'


# ==========================================
# 3. CART & CART ITEM MODELS
# ==========================================
class Cart(models.Model):
    """
    Persistent shopping cart for each registered user.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Cart for {self.user.username}"

    @property
    def total_items(self):
        return sum(item.quantity for item in self.items.all())

    @property
    def total_price(self):
        return sum(item.subtotal for item in self.items.all())


class CartItem(models.Model):
    """
    Individual product entry inside a user's Cart.
    """
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('cart', 'product')

    def __str__(self):
        return f"{self.quantity} x {self.product.name} in Cart"

    @property
    def subtotal(self):
        return self.product.price * self.quantity


# ==========================================
# 4. ORDER & ORDER ITEM MODELS
# ==========================================
class Order(models.Model):
    """
    Customer order records.
    """
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Confirmed', 'Confirmed'),
        ('Processing', 'Processing'),
        ('Shipped', 'Shipped'),
        ('Delivered', 'Delivered'),
        ('Cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    order_date = models.DateTimeField(auto_now_add=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    delivery_charge = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    grand_total = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Delivery Details
    delivery_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    city = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    pin_code = models.CharField(max_length=10)
    
    order_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Confirmed')

    class Meta:
        ordering = ['-order_date']

    def __str__(self):
        return f"Order #{self.order_code} - {self.delivery_name}"

    @property
    def order_code(self):
        return f"MM{1000 + self.id}"


class OrderItem(models.Model):
    """
    Items contained in an Order.
    """
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    product_name = models.CharField(max_length=150)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity} x {self.product_name} in Order #{self.order.id}"

    @property
    def image_url(self):
        if self.product and hasattr(self.product, 'image_url'):
            return self.product.image_url
        return '/static/images/products/default_product.jpg'


# ==========================================
# 5. PAYMENT MODEL
# ==========================================
class Payment(models.Model):
    """
    Payment details recorded for an Order.
    """
    PAYMENT_METHOD_CHOICES = [
        ('Cash on Delivery', 'Cash on Delivery'),
        ('UPI', 'UPI'),
        ('Credit/Debit Card', 'Credit/Debit Card'),
    ]

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Completed', 'Completed'),
        ('Failed', 'Failed'),
    ]

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    payment_method = models.CharField(max_length=50, choices=PAYMENT_METHOD_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Completed')
    payment_date = models.DateTimeField(auto_now_add=True)
    transaction_reference = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        ordering = ['-payment_date']

    def __str__(self):
        return f"Payment for Order #{self.order.order_code} ({self.payment_method})"
