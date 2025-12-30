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
    path('dashboard/', views.barista_dashboard, name='barista_dashboard'),
    path('order/create/', views.create_order, name='create_order'),
    path('order/<int:order_id>/update/', views.update_order_status, name='update_order_status'),
]
