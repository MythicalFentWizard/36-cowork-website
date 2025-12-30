from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'categories', views.MenuCategoryViewSet)
router.register(r'items', views.MenuItemViewSet)
router.register(r'orders', views.CafeOrderViewSet, basename='cafeorder')

urlpatterns = [
    path('api/', include(router.urls)),
    path('menu/', views.menu_list, name='menu_list'),
]
