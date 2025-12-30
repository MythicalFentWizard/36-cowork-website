from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from cafe.models import CafeOrder
from management.models import Booking

class Command(BaseCommand):
    help = 'Setup user groups and permissions'

    def handle(self, *args, **options):
        # Create Groups
        barista_group, _ = Group.objects.get_or_create(name='Barista')
        receptionist_group, _ = Group.objects.get_or_create(name='Receptionist')

        # Simple permissions for now
        self.stdout.write(self.style.SUCCESS('Successfully created Barista and Receptionist groups'))
