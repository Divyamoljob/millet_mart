"""
URL configuration for millet_mart project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Built-in Django Admin
    path('django-admin/', admin.site.urls),

    # Custom Store Admin Panel
    path('', include('admin_panel.urls')),

    # Customer Store & Shopping URLs
    path('', include('shop.urls')),
]

# Serve media and static files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
