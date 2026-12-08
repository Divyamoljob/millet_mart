from django.urls import path
from . import views

urlpatterns = [
    # Admin Authentication
    path('admin-login/', views.admin_login_view, name='admin_login'),
    path('admin-logout/', views.admin_logout_view, name='admin_logout'),

    # Admin Dashboard
    path('admin-dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('admin/dashboard/', views.admin_dashboard_view, name='admin_dashboard_alias'),

    # Product Management
    path('admin/products/', views.admin_products_view, name='admin_products'),
    path('admin/products/add/', views.admin_product_add_view, name='admin_product_add'),
    path('admin/products/edit/<int:product_id>/', views.admin_product_edit_view, name='admin_product_edit'),
    path('admin/products/delete/<int:product_id>/', views.admin_product_delete_view, name='admin_product_delete'),
    path('admin/products/toggle/<int:product_id>/', views.admin_product_toggle_view, name='admin_product_toggle'),

    # Stock Management
    path('admin/stock/', views.admin_stock_view, name='admin_stock'),

    # User Management
    path('admin/users/', views.admin_users_view, name='admin_users'),

    # Order Management
    path('admin/orders/', views.admin_orders_view, name='admin_orders'),
    path('admin/orders/<int:order_id>/', views.admin_order_detail_view, name='admin_order_detail'),

    # Payment Management
    path('admin/payments/', views.admin_payments_view, name='admin_payments'),

    # Reports
    path('admin/reports/', views.admin_reports_view, name='admin_reports'),
]
