from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

class PricingPlan(models.Model):
    name = models.CharField(max_length=50, help_text="e.g., Standard, Premium, Private Office")
    hourly_rate = models.DecimalField(max_digits=12, decimal_places=0, default=0, help_text="Price in Tomans")
    daily_rate = models.DecimalField(max_digits=12, decimal_places=0, default=0)
    weekly_rate = models.DecimalField(max_digits=12, decimal_places=0, default=0)
    monthly_rate = models.DecimalField(max_digits=12, decimal_places=0, default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Space(models.Model):
    class Zone(models.TextChoices):
        CLASSROOM = 'classroom', _('Classroom')
        LONG_TABLE = 'long_table', _('Long Table')
        MONTHLY = 'monthly', _('Monthly Desk')
        PRIVATE_ROOM = 'private', _('Private Room')

    name = models.CharField(max_length=20, unique=True, help_text="e.g., D-01, M-02")
    zone = models.CharField(max_length=20, choices=Zone.choices)
    pricing_plan = models.ForeignKey(PricingPlan, on_delete=models.SET_NULL, null=True, blank=True)
    
    # CSS Grid Coordinates (1-12 based on the 12-column grid system)
    grid_row = models.PositiveIntegerField(help_text="Grid Row Start")
    grid_col = models.PositiveIntegerField(help_text="Grid Column Start")
    grid_row_span = models.PositiveIntegerField(default=1, help_text="Height in rows")
    grid_col_span = models.PositiveIntegerField(default=1, help_text="Width in columns")

    def __str__(self):
        return f"{self.name} ({self.get_zone_display()})"

def validate_iranian_national_code(code):
    if not code.isdigit():
        raise ValidationError(_("National ID must contain only digits."))
        
    code_len = len(code)
    if code_len > 10 or code_len < 8:
        raise ValidationError(_("National ID length must be between 8 and 10 digits."))

    if len(set(code)) == 1:
        raise ValidationError(_("Invalid National ID."))

    if len(code) < 10:
        code = code.zfill(10)

    factors = [10, 9, 8, 7, 6, 5, 4, 3, 2]
    checksum = sum(int(code[i]) * factors[i] for i in range(len(code) - 1))
    remainder = checksum % 11
    last_digit = int(code[-1])

    if remainder < 2:
        if remainder != last_digit:
            raise ValidationError(_("Invalid National ID checksum."))
    else:
        if 11 - remainder != last_digit:
            raise ValidationError(_("Invalid National ID checksum."))

import uuid
import os

def get_id_card_path(instance, filename):
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    return os.path.join('id_cards/', filename)

class UserProfile(models.Model):
    class Gender(models.TextChoices):
        MALE = 'male', _('Male')
        FEMALE = 'female', _('Female')
        OTHER = 'other', _('Other')

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone_number = models.CharField(max_length=15, unique=True, help_text=_("09xxxxxxxxx"))
    national_id = models.CharField(max_length=10, unique=True, validators=[validate_iranian_national_code], null=True, blank=True)
    gender = models.CharField(max_length=10, choices=Gender.choices, default=Gender.MALE)
    national_id_image = models.ImageField(upload_to=get_id_card_path, blank=True, null=True)
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username}'s Profile"

class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        CONFIRMED = 'confirmed', _('Confirmed')
        CANCELLED = 'cancelled', _('Cancelled')

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    space = models.ForeignKey(Space, on_delete=models.CASCADE, related_name='bookings')
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    is_paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-start_time']

    def clean(self):
        from django.utils import timezone
        now = timezone.now()
        
        if self.start_time and self.start_time < now:
             raise ValidationError(_("Booking start time cannot be in the past."))

        if self.start_time and self.end_time and self.start_time >= self.end_time:
            raise ValidationError(_("End time must be after start time."))
        
        # Zone Logic
        if self.space and self.space.zone == Space.Zone.LONG_TABLE:
            duration = (self.end_time - self.start_time).total_seconds() / 3600
            if duration < 8:
                raise ValidationError(_("Long Table spaces can only be booked for a full day (minimum 8 hours)."))

    def __str__(self):
        return f"{self.user.username} - {self.space.name}"