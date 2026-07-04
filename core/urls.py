from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api-auth/', include('rest_framework.urls')), 
    path('api/auth/', include('accounts.urls')),
    path('api/storage/', include('storage.urls')),
    path('api/storage/', include('sharing.urls')),
    path('api/storage/', include('versioning.urls')),
    path('api/', include('trash.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)