"""
liser2 URL Configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # Autenticación (django-allauth)
    path('accounts/', include('allauth.urls')),
    
    # Apps propias
    path('', include('lists.urls', namespace='lists')),
    
    # API (para futuro)
    # path('api/', include('api.urls', namespace='api')),
]

# Servir archivos media en desarrollo
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    
    # Debug toolbar
    try:
        import debug_toolbar
        urlpatterns = [
            path('__debug__/', include(debug_toolbar.urls)),
        ] + urlpatterns
    except ImportError:
        pass

# Personalizar títulos del admin
admin.site.site_header = "Liser Admin"
admin.site.site_title = "Liser Admin Portal"
admin.site.index_title = "Bienvenido a Liser Admin"
