from django.contrib import admin
from django.urls import path, include
from RPS_game import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('Main.urls')),  # Include URLs from the Main app
    path('auth/', include('Auth.urls')),  # Include URLs from the Auth app
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)