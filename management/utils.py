from .models import Booking

def check_availability(space, start_time, end_time):
    """
    Checks if a space is available for a given time range.
    Returns False if there is any overlapping CONFIRMED booking.
    Overlap logic: (StartA < EndB) and (EndA > StartB)
    """
    overlaps = Booking.objects.filter(
        space=space,
        status=Booking.Status.CONFIRMED,
        start_time__lt=end_time,
        end_time__gt=start_time
    ).exists()
    
    return not overlaps
