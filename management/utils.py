from .models import Booking
from django.db.models import Q

def check_availability(space, start_time, end_time):
    """
    Checks if a space is available for a given time range.
    Returns False if there is any overlapping CONFIRMED or PENDING booking.
    Overlap logic: (StartA < EndB) and (EndA > StartB)
    """
    overlaps = Booking.objects.filter(
        space=space,
        # Check both Confirmed (booked) and Pending (in payment/process)
        status__in=[Booking.Status.CONFIRMED, Booking.Status.PENDING],
        start_time__lt=end_time,
        end_time__gt=start_time
    ).exists()
    
    return not overlaps
