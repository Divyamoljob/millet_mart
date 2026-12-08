# Millet Mart – Healthy Powdered Food E-Commerce Website

An enterprise-grade, clean, and beginner-friendly Python Django web application designed for academic evaluation (MCA / B.Tech / BCA) and production demonstration. **Millet Mart** specializes in nutritious, organic, stone-ground powdered food products like Ragi Powder, Corn Powder, Oats Powder, Bajra Powder, Jowar Powder, and Multi-Millet blends.

---

## 🌾 Project Overview

* **Project Name:** Millet Mart
* **Domain:** E-Commerce / Health Food & Agribusiness
* **Architecture:** Model-View-Template (MVT) Pattern
* **Backend:** Python 3.10+ / Django 5+ / 6+
* **Frontend:** HTML5, CSS3, JavaScript (ES6+), Bootstrap 5, FontAwesome 6
* **Database:** SQLite (default development) / MySQL (production ready)
* **Image Processing:** Pillow (Python Imaging Library)

---

## 📁 Project Directory Structure

```text
millet_mart/
│
├── manage.py                          # Django management script
├── run_server.bat                     # 1-click Windows server launcher
├── create_admin.bat                   # 1-click Windows superuser creator
├── requirements.txt                   # Python dependencies
├── db.sqlite3                         # SQLite database with seeded data
├── README.md                          # Comprehensive documentation & viva guide
│
├── millet_mart/                       # Project Configuration App
│   ├── __init__.py
│   ├── settings.py                   # Apps, DB, Static & Media settings
│   ├── urls.py                       # Root URL dispatcher
│   ├── wsgi.py                       # WSGI server gateway
│   └── asgi.py                       # ASGI async gateway
│
├── shop/                              # Customer Store Application
│   ├── migrations/                   # Database schema migration files
│   ├── management/
│   │   └── commands/
│   │       └── seed_data.py          # Automatic seeding of sample products & users
│   ├── templates/
│   │   └── shop/
│   │       ├── register.html          # Page 1: User Registration
│   │       ├── login.html             # Page 2: User Login
│   │       ├── dashboard.html         # Page 3: User Dashboard (central store hub)
│   │       ├── products.html          # All Products catalog with filters
│   │       ├── product_detail.html    # Page 4: Product Specifications & Health Benefits
│   │       ├── cart.html              # Page 5: Shopping Cart with quantity controls
│   │       ├── checkout.html          # Page 6: Delivery address and order breakdown
│   │       ├── payment.html           # Page 7: Mock Payment Gateway (COD, UPI, Card)
│   │       ├── order_confirmation.html# Page 8: Order Confirmation with Invoice
│   │       ├── my_orders.html         # Page 9: Customer Order History
│   │       ├── order_detail.html      # Individual past order details
│   │       └── profile.html           # Page 10: Customer Profile & Delivery Settings
│   ├── models.py                      # Profile, Product, Cart, CartItem, Order, OrderItem, Payment
│   ├── views.py                       # User side business logic & stock transactions
│   ├── urls.py                        # User side URL routing
│   ├── forms.py                       # Django forms for auth, profile, checkout, admin
│   ├── admin.py                       # Django built-in admin model registration
│   ├── context_processors.py          # Cart badge and item count across templates
│   └── tests.py                       # 10 automated test cases covering complete flows
│
├── admin_panel/                       # Dedicated Store Administration Application
│   ├── templates/
│   │   └── admin_panel/
│   │       ├── login.html             # Page 11: Admin Login
│   │       ├── dashboard.html         # Page 12: Admin Dashboard with 7 KPI Summary Cards
│   │       ├── products.html          # Page 13: Product Management & Availability Toggle
│   │       ├── product_form.html      # Add & Edit Product specification form
│   │       ├── stock.html             # Page 14: Stock Management & Quick Adjustment
│   │       ├── users.html             # Page 15: User Management & Activation Toggle
│   │       ├── orders.html            # Page 16: Order Lifecycle Management (Pending->Delivered)
│   │       ├── order_detail.html      # Admin full order audit & status updater
│   │       ├── payments.html          # Page 17: Payment Management & Transaction Audit
│   │       └── reports.html           # Page 18: Operational Analytics & Sales Reports
│   ├── views.py                       # Admin controller functions with @admin_required
│   └── urls.py                        # Admin panel routing
│
├── templates/                         # Base layout templates
│   ├── base.html                      # Customer base layout (Navbar, Messages, Footer)
│   └── admin_base.html                # Administrator base layout (Sidebar & Topbar)
│
├── static/                            # Static asset files
│   ├── css/
│   │   └── style.css                  # Custom styling (earthy greens & grain gold palette)
│   └── js/
│       └── main.js                    # Dynamic payment switcher, qty counters, preview
│
└── media/                             # Dynamic user & product uploads
    └── products/                      # 8 pre-seeded packaging artwork images
```

---

## 🗄️ Database Design & Entity Relationships

The database is structured to maintain strict relational integrity with foreign keys, cascade rules, and atomic transactions.

```mermaid
erDiagram
    User ||--|| Profile : "has one"
    User ||--|| Cart : "owns"
    User ||--o{ Order : "places"
    Cart ||--o{ CartItem : "contains"
    Product ||--o{ CartItem : "referenced in"
    Order ||--|{ OrderItem : "contains"
    Product ||--o{ OrderItem : "ordered as"
    Order ||--|| Payment : "settled via"

    User {
        int id PK
        string username
        string email
        string password
    }

    Profile {
        int id PK
        int user_id FK
        string full_name
        string phone
        string address
        string city
        string district
        string pin_code
    }

    Product {
        int id PK
        string name
        string category
        text description
        text ingredients
        text health_benefits
        string weight
        decimal price
        int stock_quantity
        int minimum_stock
        string image
        boolean is_available
    }

    Cart {
        int id PK
        int user_id FK
        datetime updated_at
    }

    CartItem {
        int id PK
        int cart_id FK
        int product_id FK
        int quantity
    }

    Order {
        int id PK
        int user_id FK
        datetime order_date
        decimal total_amount
        decimal delivery_charge
        decimal grand_total
        string delivery_name
        string phone
        text address
        string city
        string district
        string pin_code
        string order_status
    }

    OrderItem {
        int id PK
        int order_id FK
        int product_id FK
        string product_name
        int quantity
        decimal price
        decimal subtotal
    }

    Payment {
        int id PK
        int order_id FK
        string payment_method
        decimal amount
        string payment_status
        datetime payment_date
        string transaction_reference
    }
```

---

## 🚀 Quick Start Guide

### Step 1: Install Dependencies
Open your terminal in the `millet_mart` directory:
```bash
pip install -r requirements.txt
```
*(Dependencies: Django >= 5.0, Pillow >= 10.0)*

### Step 2: Apply Database Migrations
Create all SQLite tables:
```bash
python manage.py makemigrations shop
python manage.py migrate
```

### Step 3: Seed Sample Products & Demo Accounts
Run the automated seed command to generate sample products, artwork images, and demo accounts:
```bash
python manage.py seed_data
```

### Step 4: Run the Development Server
```bash
python manage.py runserver
```
Or simply double-click `run_server.bat` on Windows!

The server will start at **http://127.0.0.1:8000/**.

---

## 🔑 Pre-configured Demo Accounts

| Role | Username | Password | Purpose |
| :--- | :--- | :--- | :--- |
| **Store Administrator** | `admin` | `admin123` | Access `/admin-login/` or `/admin-dashboard/` |
| **Customer** | `customer` | `customer123` | Access storefront, cart, checkout, orders |

*(You can also register any new customer account at `/register/` or create a new superuser using `python manage.py createsuperuser` or `create_admin.bat`)*

---

## 🛒 End-to-End User Flow (Pages 1 - 10)

1. **Registration (`/register/`):** Enter name, username, email, phone, date of birth, and password. Registration is limited to users aged 25–40; the DOB is stored in the user's profile. Validates duplicate username/email and matching passwords. Creates `User`, `Profile`, and `Cart`.
2. **Login (`/login/`):** Authenticates via username or email and permits login only while the profile has a DOB confirming an age of 25–40. Redirects eligible users to `/dashboard/`.
3. **User Dashboard (`/dashboard/`):** Personalized welcome banner, search & category filters, product cards showing name, price, weight, live stock, quantity selector, and Add to Cart button.
4. **Product Details (`/product/<id>/`):** Detailed specifications, nutritional ingredients, therapeutic health benefits, stock alert badges, and related products.
5. **Shopping Cart (`/cart/`):** Displays user's persistent cart, unit price, quantity increment/decrement, subtotal calculation, free delivery threshold calculation, and proceed to checkout.
6. **Checkout (`/checkout/`):** Pre-populated delivery address from user profile, order item review, delivery fee calculation, and transition to payment.
7. **Simulated Payment (`/payment/`):** Choice of Cash on Delivery, UPI (with mock VPA), or Credit/Debit Card (with mock card inputs). Executes under atomic database transaction (`transaction.atomic()`):
   - Verifies stock availability for each item.
   - Creates `Order` and `OrderItem` records.
   - Deducts product inventory (`product.stock_quantity -= quantity`).
   - Creates `Payment` record with unique transaction reference.
   - Clears cart items and session storage.
8. **Order Confirmation (`/order-confirmation/<id>/`):** Displays unique order code (e.g., `#MM1001`), customer information, payment method, delivery address, and ordered items.
9. **My Orders (`/my-orders/`):** Lists all past customer orders with status badges (*Confirmed*, *Processing*, *Shipped*, *Delivered*, *Cancelled*).
10. **Customer Profile (`/profile/`):** Allows customers to view and update contact information, shipping address, and view order summary.

---

## 🛠️ Administrator Panel Flow (Pages 11 - 18)

1. **Admin Login (`/admin-login/`):** Dedicated administrator portal protected by Django authentication and staff authorization checks.
2. **Admin Dashboard (`/admin-dashboard/`):** Displays 7 live KPI cards:
   - Total Customers
   - Total Products
   - Available Stock in Warehouse
   - Total Sales Revenue (₹)
   - Total Orders
   - Pending Orders
   - Completed Orders
   - Recent 6 customer orders
   - Real-time low-stock inventory alerts
3. **Product Management (`/admin/products/`):** Full CRUD (Create, Read, Update, Delete) for healthy powdered foods, image upload preview, and instantaneous availability toggle (*Active* / *Hidden*).
4. **Stock Control (`/admin/stock/`):** Real-time inventory table with status indicators (*Available*, *Low Stock*, *Out of Stock*), manual stock input, and one-click quick adjustments (+5 / -5 units).
5. **User Management (`/admin/users/`):** View registered customers, search by name/email/phone, view complete profile and total orders placed, and toggle account activation (*Active* / *Inactive*). Passwords are never displayed.
6. **Order Management (`/admin/orders/`):** View all customer orders with status dropdowns to advance fulfillment:
   $$\text{Pending} \longrightarrow \text{Confirmed} \longrightarrow \text{Processing} \longrightarrow \text{Shipped} \longrightarrow \text{Delivered}$$
   or mark as *Cancelled* (which automatically restocks warehouse inventory).
7. **Payment Management (`/admin/payments/`):** Audit all financial transactions, filter by payment method (*COD*, *UPI*, *Card*), verify payment status, and view total collected revenue.
8. **Operational Reports (`/admin/reports/`):** Date-range filtered reporting of sales revenue, order volumes, best-selling powders ranked by units sold and revenue, low-stock items, and out-of-stock items, with built-in print/export styling.

---

## 🗄️ Switching to MySQL (Optional)

If your academic institution requires MySQL instead of SQLite:

1. Install MySQL driver:
   ```bash
   pip install mysqlclient
   ```
2. Create a database in MySQL Workbench or command line:
   ```sql
   CREATE DATABASE millet_mart_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
3. Open `millet_mart/settings.py` and replace the `DATABASES` block with:
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.mysql',
           'NAME': 'millet_mart_db',
           'USER': 'root',
           'PASSWORD': 'your_mysql_password',
           'HOST': '127.0.0.1',
           'PORT': '3306',
       }
   }
   ```
4. Run migrations:
   ```bash
   python manage.py migrate
   python manage.py seed_data
   ```

---

## 🧪 Automated Testing

The project includes an end-to-end automated test suite in `shop/tests.py`. Run the tests anytime with:
```bash
python manage.py test shop
```
**Test Results:**
```text
Ran 10 tests in ~14s
OK (100% Passing)
```
Covers:
* Registration validation & password mismatch handling
* Login & logout session security
* Out-of-stock boundary conditions on Add to Cart
* Quantity updates and cart removal
* Atomic checkout & inventory deduction
* Non-staff access prevention to admin panel
* Admin product CRUD & stock adjustments
* Order status transitions

---

## 🎓 Academic Viva Voce Q&A Reference

### Q1: What is the architecture of Django used in this project?
**Answer:** Django uses the **Model-View-Template (MVT)** architectural pattern:
* **Model:** Handles data structure, relationships, and queries (`shop/models.py`).
* **View:** Implements business logic, authentication, stock checking, and transaction processing (`shop/views.py`, `admin_panel/views.py`).
* **Template:** Handles presentation and UI rendering with Django template tags and Bootstrap (`templates/`).

### Q2: How does the application prevent overselling (negative stock)?
**Answer:** Two levels of validation are implemented:
1. *Client/View Level:* On adding to cart, the requested quantity plus existing cart quantity is compared against `product.stock_quantity`.
2. *Database Transaction Level:* When the customer confirms payment, Django's `transaction.atomic()` with `select_for_update()` locks and re-verifies inventory. If any product has insufficient stock, the transaction is rolled back and the user is alerted.

### Q3: How is customer security and authorization enforced?
**Answer:** 
* Passwords are never stored in plain text; they are hashed using Django's PBKDF2 with SHA256 algorithm.
* CSRF (Cross-Site Request Forgery) tokens (`{% csrf_token %}`) protect all POST forms.
* Customer pages use `@login_required` decorators.
* Admin views use a custom `@admin_required` decorator verifying `request.user.is_authenticated and request.user.is_staff`.
* Customers can only access orders where `user = request.user`.

### Q4: Why is a separate Profile model used instead of modifying AbstractUser?
**Answer:** Extending Django's built-in `User` model using a `OneToOneField` `Profile` is the recommended Django best practice for standard applications. It keeps authentication logic lean while cleanly segregating shipping, contact, and address data.

---

**Developed for Academic Demonstration & Evaluation** | Millet Mart © 2026
