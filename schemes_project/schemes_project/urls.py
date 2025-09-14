from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.sitemaps.views import sitemap
from schemes.views import SchemeSitemap
from rest_framework.authtoken import views as drf_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('schemes.urls')),
    path('api/', include('schemes.api_urls')),
    path('api/token-auth/', drf_views.obtain_auth_token, name='api_token_auth'),
    path('sitemap.xml', sitemap, {'sitemaps': {'schemes': SchemeSitemap}}, name='django.contrib.sitemaps.views.sitemap'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
