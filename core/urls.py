from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from management import views as management_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/signup/', management_views.signup_view, name='signup'),
    path('accounts/', include('django.contrib.auth.urls')),
    path('cafe/', include('cafe.urls')),
    path('', include('management.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)