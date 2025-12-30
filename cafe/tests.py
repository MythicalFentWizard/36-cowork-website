from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import MenuCategory, MenuItem, CafeOrder, OrderItem

class CafeOrderTests(TestCase):
    def setUp(self):
        # Create a user (staff)
        self.user = User.objects.create_user(username='barista', password='password', is_staff=True)
        self.client = Client()
        self.client.login(username='barista', password='password')
        
        # Create menu data
        self.category = MenuCategory.objects.create(name='Drinks', order=1)
        self.item = MenuItem.objects.create(
            category=self.category,
            name='Espresso',
            price=15000,
            is_available=True
        )

    def test_create_order_pos(self):
        """Test creating an order via the POS view"""
        url = reverse('create_order')
        
        # Data simulating the POS form submission
        data = {
            'table_number': '10',
            'items': [str(self.item.id)],
            'quantities': ['2']
        }
        
        response = self.client.post(url, data)
        
        # Should redirect to dashboard
        self.assertRedirects(response, reverse('barista_dashboard'))
        
        # Check Database
        order = CafeOrder.objects.first()
        self.assertIsNotNone(order)
        self.assertEqual(order.table_number, '10')
        self.assertEqual(order.status, CafeOrder.Status.PENDING)
        
        order_item = OrderItem.objects.first()
        self.assertIsNotNone(order_item)
        self.assertEqual(order_item.menu_item, self.item)
        self.assertEqual(order_item.quantity, 2)
        self.assertEqual(order_item.price_at_time, 15000)

    def test_create_empty_order(self):
        """Test that submitting an empty order fails gracefully"""
        url = reverse('create_order')
        data = {
            'table_number': '10',
            'items': [], # No items
            'quantities': []
        }
        
        response = self.client.post(url, data)
        
        # Should stay on page (200) and show error
        self.assertEqual(response.status_code, 200)
        self.assertEqual(CafeOrder.objects.count(), 0)
        
        # Check messages (conceptually, testing messages requires parsing response context)
        messages = list(response.context['messages'])
        self.assertTrue(any("سفارش نمی‌تواند خالی باشد" in str(m) for m in messages))
