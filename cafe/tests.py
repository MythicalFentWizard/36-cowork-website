from django.test import TestCase
from django.contrib.auth.models import User
from .models import MenuCategory, MenuItem, CafeOrder, OrderItem

class CafeOrderTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        self.category = MenuCategory.objects.create(name='Drinks', order=1)
        self.item = MenuItem.objects.create(
            category=self.category,
            name='Coffee',
            price=15000,
            is_available=True
        )

    def test_create_order(self):
        """Test creating an order with items via the model (Integration test logic)"""
        order = CafeOrder.objects.create(user=self.user)
        OrderItem.objects.create(order=order, menu_item=self.item, quantity=2)
        
        self.assertEqual(order.user.username, 'testuser')
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(order.total_price, 30000) # 15000 * 2

    def test_order_price_snapshot(self):
        """Test that OrderItem snapshots the price"""
        # Create order item
        order = CafeOrder.objects.create(user=self.user)
        order_item = OrderItem.objects.create(order=order, menu_item=self.item, quantity=1)
        
        # Change menu price
        self.item.price = 20000
        self.item.save()
        
        # Order item price should remain 15000
        self.assertEqual(order_item.price_at_time, 15000)