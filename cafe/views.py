from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import MenuCategory, MenuItem, CafeOrder
from .serializers import MenuCategorySerializer, MenuItemSerializer, CafeOrderSerializer

class MenuCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MenuCategory.objects.all()
    serializer_class = MenuCategorySerializer

class MenuItemViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MenuItem.objects.filter(is_available=True)
    serializer_class = MenuItemSerializer
    filterset_fields = ['category']

class CafeOrderViewSet(viewsets.ModelViewSet):
    serializer_class = CafeOrderSerializer
    permission_classes = [permissions.IsAuthenticated] # For now, require login

    def get_queryset(self):
        # Users see only their orders
        return CafeOrder.objects.filter(user=self.request.user).order_by('-created_at')

    def perform_create(self, serializer):
        # Automatically set the user
        serializer.save(user=self.request.user)

def menu_list(request):
    from django.shortcuts import render
    categories = MenuCategory.objects.prefetch_related('items').all()
    return render(request, 'cafe/menu.html', {'categories': categories})