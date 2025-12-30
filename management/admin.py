from django.contrib import admin
from .models import PricingPlan, Space, UserProfile, Booking

@admin.register(PricingPlan)
class PricingPlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'hourly_rate', 'daily_rate', 'is_active')
    list_editable = ('is_active',)

@admin.register(Space)
class SpaceAdmin(admin.ModelAdmin):
    list_display = ('name', 'zone', 'pricing_plan', 'grid_row', 'grid_col')
    list_filter = ('zone', 'pricing_plan')
    search_fields = ('name',)

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone_number', 'is_verified')
    list_filter = ('is_verified',)
    search_fields = ('user__username', 'user__email', 'phone_number')

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('user', 'space', 'start_time', 'end_time', 'status', 'is_paid')
    list_filter = ('status', 'is_paid', 'start_time')
    search_fields = ('user__username', 'space__name')