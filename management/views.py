from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Space, Booking
from .utils import check_availability
from .forms import BookingForm, SignUpForm

def signup_view(request):
    from django.contrib.auth import login
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "ثبت نام با موفقیت انجام شد!")
            return redirect('management:floor_plan')
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})

def floor_plan(request):
    """Renders the interactive floor plan."""
    now = timezone.now()
    spaces = Space.objects.select_related('pricing_plan').all()
    
    occupied_space_ids = Booking.objects.filter(
        start_time__lte=now,
        end_time__gte=now,
        status=Booking.Status.CONFIRMED
    ).values_list('space_id', flat=True)
    
    occupied_ids_set = set(occupied_space_ids)

    for space in spaces:
        space.current_status = 'reserved' if space.id in occupied_ids_set else 'available'

    return render(request, 'home.html', {'spaces': spaces})

@login_required
def book_space(request, space_id):
    """Handles the booking process for a specific space."""
    space = get_object_or_404(Space, id=space_id)
    
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.space = space
            
            # Check availability before saving
            if check_availability(space, booking.start_time, booking.end_time):
                booking.status = Booking.Status.CONFIRMED # Auto-confirm for now as per plan logic
                booking.save()
                messages.success(request, f"رزرو {space.name} با موفقیت انجام شد!")
                return redirect('management:floor_plan')
            else:
                messages.error(request, "این فضا برای زمان انتخاب شده قبلاً رزرو شده است.")
    else:
        # Pre-fill space if accessed via GET (though usually it's a modal/HTMX)
        form = BookingForm(initial={'space': space})

    return render(request, 'management/book_space.html', {'form': form, 'space': space})

def checkout_dashboard(request):
    from django.db.models import Sum
    from django.contrib.auth.models import User
    from cafe.models import CafeOrder
    
    query = request.GET.get('q')
    user = None
    unpaid_bookings = []
    unpaid_orders = []
    total_due = 0
    
    if query:
        # Simple search by username
        user = User.objects.filter(username__icontains=query).first()
        
        if user:
            unpaid_bookings = Booking.objects.filter(user=user, is_paid=False, status=Booking.Status.CONFIRMED)
            unpaid_orders = CafeOrder.objects.filter(user=user, is_paid=False).exclude(status=CafeOrder.Status.CANCELLED)
            
            # Calculate totals (naive loop for now, optimize with aggregation later if needed)
            booking_total = sum(b.space.pricing_plan.daily_rate for b in unpaid_bookings if b.space.pricing_plan) # Simplified logic
            # Note: Real logic needs to account for duration (hourly/daily)
            
            # For this MVP, let's assume Daily Rate for all bookings for simplicity or add a property to Booking model
            # Let's fix this properly.
            
            order_total = sum(o.total_price for o in unpaid_orders)
            
            # Re-calculating booking total properly requires a method on Booking.
            # For now, let's assume we sum up the daily rates. 
            booking_total = 0
            for b in unpaid_bookings:
                 # Fallback logic if pricing plan is missing
                 rate = b.space.pricing_plan.daily_rate if b.space.pricing_plan else 0
                 booking_total += rate

            total_due = booking_total + order_total

    return render(request, 'management/checkout.html', {
        'search_user': user,
        'unpaid_bookings': unpaid_bookings,
        'unpaid_orders': unpaid_orders,
        'total_due': total_due,
        'query': query
    })

def process_checkout(request, user_id):
    from django.db import transaction
    from django.contrib.auth.models import User
    from cafe.models import CafeOrder
    
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        with transaction.atomic():
            # Mark bookings as paid
            Booking.objects.filter(user=user, is_paid=False, status=Booking.Status.CONFIRMED).update(is_paid=True)
            
            # Mark cafe orders as paid
            CafeOrder.objects.filter(user=user, is_paid=False).exclude(status=CafeOrder.Status.CANCELLED).update(is_paid=True)
            
            messages.success(request, f"پرداخت با موفقیت برای {user.username} انجام شد!")
            
    return redirect('management:checkout_dashboard')

