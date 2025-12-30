from django.db import models
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _

class MenuCategory(models.Model):
    name = models.CharField(max_length=50)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'name']
        verbose_name_plural = "Menu Categories"

    def __str__(self):
        return self.name

class MenuItem(models.Model):
    category = models.ForeignKey(MenuCategory, on_delete=models.CASCADE, related_name='items')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=0, help_text="Price in Tomans")
    image = models.ImageField(upload_to='menu_items/', blank=True, null=True)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class GuestSession(models.Model):
    """Tracks non-authenticated users via a simple session or token."""
    session_key = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Guest {self.session_key[:8]}"

class CafeOrder(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        PREPARING = 'preparing', _('Preparing')
        DELIVERED = 'delivered', _('Delivered')
        CANCELLED = 'cancelled', _('Cancelled')

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='cafe_orders')
    guest_session = models.ForeignKey(GuestSession, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    
    # Link to a specific booking for "Room Service" (delivery to desk)
    booking = models.ForeignKey('management.Booking', on_delete=models.SET_NULL, null=True, blank=True, related_name='cafe_orders')
    
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    is_paid = models.BooleanField(default=False)
    
    # Simple table number if not linked to a booking/space
    table_number = models.CharField(max_length=10, blank=True, null=True, help_text="For walk-in cafe guests")

    def __str__(self):
        return f"Order #{self.id} - {self.get_status_display()}"

    @property
    def total_price(self):
        return sum(item.subtotal for item in self.items.all())

class OrderItem(models.Model):
    order = models.ForeignKey(CafeOrder, on_delete=models.CASCADE, related_name='items')
    menu_item = models.ForeignKey(MenuItem, on_delete=models.SET_NULL, null=True)
    quantity = models.PositiveIntegerField(default=1)
    price_at_time = models.DecimalField(max_digits=10, decimal_places=0, help_text="Snapshot of price")

    def save(self, *args, **kwargs):
        if not self.price_at_time and self.menu_item:
            self.price_at_time = self.menu_item.price
        super().save(*args, **kwargs)

    @property
    def subtotal(self):
        return self.price_at_time * self.quantity