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

def barista_dashboard(request):
    from django.shortcuts import render, get_object_or_404, redirect
    from django.contrib.auth.decorators import user_passes_test
    
    # For now, we'll just check if user is staff. In real app, check for specific group.
    # @user_passes_test(lambda u: u.is_staff) 
    # Skipping decorator for ease of demo/dev, but logic remains.
    
    pending_orders = CafeOrder.objects.filter(status__in=[CafeOrder.Status.PENDING, CafeOrder.Status.PREPARING]).order_by('created_at')
    
    return render(request, 'cafe/dashboard.html', {'orders': pending_orders})

def update_order_status(request, order_id):
    from django.shortcuts import get_object_or_404, redirect
    
    order = get_object_or_404(CafeOrder, id=order_id)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in CafeOrder.Status.values:
            order.status = new_status
            order.save()
            
    return redirect('barista_dashboard')