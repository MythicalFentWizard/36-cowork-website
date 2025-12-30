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
    from django.db import transaction
    
    # We get the object here, but we'll lock it inside the transaction block if POST
    space_obj = get_object_or_404(Space, id=space_id)
    
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.space = space_obj
            
            try:
                with transaction.atomic():
                    # Lock the space row to serialize bookings for this space
                    # select_for_update() requires a queryset, so we filter by ID
                    locked_space = Space.objects.select_for_update().get(id=space_id)
                    
                    # Check availability (now safe from race conditions for this space)
                    if check_availability(locked_space, booking.start_time, booking.end_time):
                        booking.status = Booking.Status.CONFIRMED # Auto-confirm for now as per plan logic
                        booking.save()
                        messages.success(request, f"رزرو {locked_space.name} با موفقیت انجام شد!")
                        return redirect('management:floor_plan')
                    else:
                        messages.error(request, "این فضا برای زمان انتخاب شده قبلاً رزرو شده است.")
            except Exception as e:
                 messages.error(request, f"خطا در ثبت رزرو: {e}")
                 
    else:
        # Pre-fill space if accessed via GET
        form = BookingForm(initial={'space': space_obj})

    template_name = 'management/book_space.html'
    if (request.headers.get('HX-Request') or 
        request.GET.get('modal') or 
        request.headers.get('x-requested-with') == 'XMLHttpRequest'):
        template_name = 'management/book_space_partial.html'

    return render(request, template_name, {'form': form, 'space': space_obj})

from django.contrib.auth.decorators import login_required, user_passes_test

def is_staff_or_receptionist(user):
    return user.is_staff or user.groups.filter(name='Receptionist').exists()

@login_required
@user_passes_test(is_staff_or_receptionist)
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
            unpaid_bookings = Booking.objects.filter(user=user, is_paid=False, status=Booking.Status.CONFIRMED).select_related('space__pricing_plan')
            unpaid_orders = CafeOrder.objects.filter(user=user, is_paid=False).exclude(status=CafeOrder.Status.CANCELLED).prefetch_related('items')
            
            # Calculate Booking Total properly based on duration
            booking_total = 0
            for b in unpaid_bookings:
                if b.space.pricing_plan:
                    # Calculate duration in days (rounding up)
                    duration = b.end_time - b.start_time
                    days = max(1, duration.days + (1 if duration.seconds > 0 else 0))
                    # For now, using daily rate. Logic can be expanded for hourly.
                    rate = b.space.pricing_plan.daily_rate
                    booking_total += rate * days
            
            order_total = sum(o.total_price for o in unpaid_orders)
            total_due = booking_total + order_total

    return render(request, 'management/checkout.html', {
        'search_user': user,
        'unpaid_bookings': unpaid_bookings,
        'unpaid_orders': unpaid_orders,
        'total_due': total_due,
        'query': query
    })

@login_required
@user_passes_test(is_staff_or_receptionist)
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

