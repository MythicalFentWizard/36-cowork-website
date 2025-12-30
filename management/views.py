from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Space, Booking
from .utils import check_availability
from .forms import BookingForm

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
                messages.success(request, f"Successfully booked {space.name}!")
                return redirect('management:floor_plan')
            else:
                messages.error(request, "This space is already booked for the selected time.")
    else:
        # Pre-fill space if accessed via GET (though usually it's a modal/HTMX)
        form = BookingForm(initial={'space': space})

    return render(request, 'management/book_space.html', {'form': form, 'space': space})
