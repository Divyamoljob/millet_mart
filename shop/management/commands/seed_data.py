import os
from datetime import timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.conf import settings
from django.utils import timezone
from shop.models import Product, Profile, Cart, Order, OrderItem, Payment

class Command(BaseCommand):
    help = 'Seeds initial sample products, realistic food pictures, demo users, and store data.'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.NOTICE("Initializing Millet Mart Sample Data with realistic food photos..."))

        # 1. Create Superuser / Admin
        admin_user, admin_created = User.objects.get_or_create(username='admin', defaults={
            'email': 'admin@milletmart.com',
            'first_name': 'Store',
            'last_name': 'Administrator',
            'is_staff': True,
            'is_superuser': True,
        })
        if admin_created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS("[OK] Admin created: admin / admin123"))
        else:
            admin_user.is_staff = True
            admin_user.is_superuser = True
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS("[OK] Admin password updated: admin / admin123"))

        # 2. Create Demo Customer
        customer, cust_created = User.objects.get_or_create(username='customer', defaults={
            'email': 'customer@milletmart.com',
            'first_name': 'Aarav Sharma',
            'is_staff': False,
        })
        if cust_created:
            customer.set_password('customer123')
            customer.save()
            self.stdout.write(self.style.SUCCESS("[OK] Customer created: customer / customer123"))
        else:
            customer.set_password('customer123')
            customer.save()

        # Update customer profile
        cust_profile, _ = Profile.objects.get_or_create(user=customer)
        cust_profile.full_name = 'Aarav Sharma'
        cust_profile.phone = '9876543210'
        cust_profile.address = 'Flat 402, Green Valley Apartments, 12th Main Road'
        cust_profile.city = 'Bengaluru'
        cust_profile.district = 'Bengaluru Urban'
        cust_profile.pin_code = '560034'
        cust_profile.date_of_birth = timezone.localdate() - timedelta(days=30 * 365)
        cust_profile.save()

        Cart.objects.get_or_create(user=customer)

        # 3. Sample Products with Realistic Raw Food & Spice Photography (in bowls/wooden containers, no branding)
        sample_products = [
            {
                'name': 'Ragi Powder',
                'category': 'Millet Powder',
                'description': 'Pure stone-ground finger millet (ragi) flour in a traditional wooden bowl, retaining natural bran nutrients and dietary fiber.',
                'ingredients': '100% Sprouted Finger Millet (Ragi)',
                'health_benefits': 'Exceptionally high in natural Calcium for bone strength, rich in fiber, controls diabetes and regulates blood sugar.',
                'weight': '500g',
                'price': Decimal('180.00'),
                'stock_quantity': 25,
                'minimum_stock': 10,
                'image_rel': 'products/ragi_powder_v2.jpg',
            },
            {
                'name': 'Corn Powder',
                'category': 'Grain Powder',
                'description': 'Finely milled sun-dried golden sweet corn flour presented in a handcrafted bowl, ideal for porridge, soups, and healthy baking.',
                'ingredients': '100% Sun-Dried Golden Sweet Corn',
                'health_benefits': 'Rich in vision-boosting antioxidants (lutein and zeaxanthin), high in digestive dietary fiber, and naturally gluten-free.',
                'weight': '500g',
                'price': Decimal('150.00'),
                'stock_quantity': 20,
                'minimum_stock': 10,
                'image_rel': 'products/corn_powder.jpg',
            },
            {
                'name': 'Oats Powder',
                'category': 'Grain Powder',
                'description': 'Wholesome finely ground rolled oats flour in an earthy bowl with whole oat flakes, supporting heart health and vitality.',
                'ingredients': '100% Whole Grain Rolled Oats',
                'health_benefits': 'Clinically proven to reduce bad cholesterol (LDL), aids healthy weight management, and provides sustained morning energy.',
                'weight': '500g',
                'price': Decimal('200.00'),
                'stock_quantity': 15,
                'minimum_stock': 10,
                'image_rel': 'products/oats_powder.jpg',
            },
            {
                'name': 'Wheat Powder',
                'category': 'Grain Powder',
                'description': 'Stone-ground whole wheat chakki flour in a rustic container with golden wheat stalks, preserving the natural germ and bran.',
                'ingredients': '100% Farm-Fresh Whole Wheat Grains',
                'health_benefits': 'Great source of complex carbohydrates, Vitamin B complex, plant proteins, and supports regular digestive wellness.',
                'weight': '500g',
                'price': Decimal('140.00'),
                'stock_quantity': 25,
                'minimum_stock': 10,
                'image_rel': 'products/wheat_powder.jpg',
            },
            {
                'name': 'Rice Powder',
                'category': 'Grain Powder',
                'description': 'Silky white raw rice flour in a wooden bowl with grain accents, perfect for traditional idiyappam, appam, and gluten-free recipes.',
                'ingredients': '100% Premium Selected Raw Rice Grains',
                'health_benefits': 'Easily digestible, allergen-free, instant natural energy, ideal for sensitive stomachs, toddlers, and elders.',
                'weight': '500g',
                'price': Decimal('130.00'),
                'stock_quantity': 28,
                'minimum_stock': 10,
                'image_rel': 'products/rice_powder.jpg',
            },
            {
                'name': 'Millet Powder',
                'category': 'Millet Powder',
                'description': 'Nutrient-rich ancient millet flour blend in an artisanal wooden bowl, ground from whole unpolished millet seeds.',
                'ingredients': '100% Pure Whole Foxtail & Little Millets',
                'health_benefits': 'Low glycemic index, rich in dietary fiber, phosphorus, and essential minerals for cardiovascular health.',
                'weight': '500g',
                'price': Decimal('190.00'),
                'stock_quantity': 24,
                'minimum_stock': 10,
                'image_rel': 'products/millet_powder_v2.jpg',
            },
            {
                'name': 'Multi-Millet Powder',
                'category': 'Blended Powder',
                'description': 'A powerhouse superfood blend of 7 ancient millets displayed in a rustic bowl with raw grains, delivering balanced nutrition.',
                'ingredients': 'Sprouted Ragi, Jowar, Bajra, Foxtail, Kodo, Little, and Barnyard Millets',
                'health_benefits': 'Complete amino acid profile, high plant protein & micronutrients, strengthens body immunity, and boosts stamina.',
                'weight': '500g',
                'price': Decimal('220.00'),
                'stock_quantity': 30,
                'minimum_stock': 10,
                'image_rel': 'products/multi_millet_powder_v2.jpg',
            },
            # Note: Cardamom & Black Pepper (Organic Spices) are planned future enhancements.
            {
                'name': 'Bajra Powder',
                'category': 'Millet Powder',
                'description': 'Nutrient-dense pearl millet (bajra) flour in a handcrafted bowl, ground from whole pearl grains for wholesome rotis and bhakris.',
                'ingredients': '100% Organic Pearl Millet (Bajra)',
                'health_benefits': 'Loaded with iron to combat anemia, provides rich phosphorus and zinc, and delivers hearty warmth and endurance.',
                'weight': '500g',
                'price': Decimal('170.00'),
                'stock_quantity': 18,
                'minimum_stock': 10,
                'image_rel': 'products/bajra_powder.svg',
            },
            {
                'name': 'Jowar Powder',
                'category': 'Millet Powder',
                'description': 'Gluten-free white sorghum (jowar) powder in an earthy wooden bowl, finely milled for soft rotis, bhakris, and nutritious health drinks.',
                'ingredients': '100% Selected White Sorghum (Jowar)',
                'health_benefits': 'Naturally gluten-free, rich in copper and magnesium for bone density, low glycemic index, and supports gut microbiome.',
                'weight': '500g',
                'price': Decimal('175.00'),
                'stock_quantity': 22,
                'minimum_stock': 10,
                'image_rel': 'products/jowar_powder_v2.jpg',
            },
        ]

        for p_data in sample_products:
            # Verify media image exists; otherwise use default
            abs_image_path = os.path.join(settings.MEDIA_ROOT, p_data['image_rel'])
            chosen_image = p_data['image_rel'] if os.path.exists(abs_image_path) else 'products/default_product.jpg'

            product, created = Product.objects.get_or_create(
                name=p_data['name'],
                defaults={
                    'category': p_data['category'],
                    'description': p_data['description'],
                    'ingredients': p_data['ingredients'],
                    'health_benefits': p_data['health_benefits'],
                    'weight': p_data['weight'],
                    'price': p_data['price'],
                    'stock_quantity': p_data['stock_quantity'],
                    'minimum_stock': p_data['minimum_stock'],
                    'image': chosen_image,
                    'is_available': True,
                }
            )
            if not created:
                product.category = p_data['category']
                product.description = p_data['description']
                product.ingredients = p_data['ingredients']
                product.health_benefits = p_data['health_benefits']
                product.weight = p_data['weight']
                product.price = p_data['price']
                product.stock_quantity = p_data['stock_quantity']
                product.minimum_stock = p_data['minimum_stock']
                product.image = chosen_image
                product.is_available = True
                product.save()

            self.stdout.write(self.style.SUCCESS(f"[OK] Product updated with realistic photo: {product.name} (Rs.{product.price})"))

        # 4. Create an initial sample order for realistic reporting
        if not Order.objects.filter(user=customer).exists():
            ragi = Product.objects.get(name='Ragi Powder')
            multi = Product.objects.get(name='Multi-Millet Powder')
            
            subtotal = (ragi.price * 2) + (multi.price * 1) # 180*2 + 220 = 580
            grand_total = subtotal # free delivery

            order = Order.objects.create(
                user=customer,
                total_amount=subtotal,
                delivery_charge=Decimal('0.00'),
                grand_total=grand_total,
                delivery_name='Aarav Sharma',
                phone='9876543210',
                address='Flat 402, Green Valley Apartments, 12th Main Road',
                city='Bengaluru',
                district='Bengaluru Urban',
                pin_code='560034',
                order_status='Confirmed',
            )

            OrderItem.objects.create(
                order=order,
                product=ragi,
                product_name=ragi.name,
                quantity=2,
                price=ragi.price,
                subtotal=ragi.price * 2
            )
            OrderItem.objects.create(
                order=order,
                product=multi,
                product_name=multi.name,
                quantity=1,
                price=multi.price,
                subtotal=multi.price * 1
            )

            Payment.objects.create(
                order=order,
                payment_method='UPI',
                amount=grand_total,
                payment_status='Completed',
                transaction_reference='MMTXN78491A2B'
            )
            self.stdout.write(self.style.SUCCESS("[OK] Seeded demo completed order #MM1001 with UPI payment"))

        self.stdout.write(self.style.SUCCESS("\nAll sample products, realistic food photos, and accounts successfully seeded!"))
