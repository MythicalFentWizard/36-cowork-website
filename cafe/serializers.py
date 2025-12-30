from rest_framework import serializers
from .models import MenuCategory, MenuItem, CafeOrder, OrderItem, GuestSession
from management.models import Booking

class MenuCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = MenuCategory
        fields = ['id', 'name', 'order']

class MenuItemSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = MenuItem
        fields = ['id', 'name', 'description', 'price', 'image', 'is_available', 'category', 'category_name']

class OrderItemSerializer(serializers.ModelSerializer):
    menu_item_name = serializers.CharField(source='menu_item.name', read_only=True)
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=0, read_only=True)

    class Meta:
        model = OrderItem
        fields = ['id', 'menu_item', 'menu_item_name', 'quantity', 'price_at_time', 'subtotal']
        read_only_fields = ['price_at_time']

class CafeOrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    total_price = serializers.DecimalField(max_digits=12, decimal_places=0, read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = CafeOrder
        fields = ['id', 'user', 'guest_session', 'booking', 'status', 'status_display', 'items', 'total_price', 'created_at', 'is_paid', 'table_number']
        read_only_fields = ['user', 'guest_session', 'created_at', 'status', 'is_paid']

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        
        # Determine context (User vs Guest) from the request context passed to serializer
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            validated_data['user'] = request.user
        
        # Logic to link to guest session if provided (omitted for brevity, can be expanded)

        order = CafeOrder.objects.create(**validated_data)
        
        for item_data in items_data:
            OrderItem.objects.create(order=order, **item_data)
        
        return order
