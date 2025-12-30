from django.core.management.base import BaseCommand
from management.models import Space, PricingPlan

class Command(BaseCommand):
    help = 'Seeds the database with spaces matching the floor plan'

    def handle(self, *args, **kwargs):
        self.stdout.write("Seeding spaces...")

        # ensure pricing plans exist
        standard_plan, _ = PricingPlan.objects.get_or_create(
            name="Standard Desk", 
            defaults={'daily_rate': 150000, 'hourly_rate': 30000}
        )
        private_plan, _ = PricingPlan.objects.get_or_create(
            name="Private Office", 
            defaults={'daily_rate': 500000, 'hourly_rate': 80000}
        )
        meeting_plan, _ = PricingPlan.objects.get_or_create(
            name="Meeting Room", 
            defaults={'daily_rate': 1000000, 'hourly_rate': 200000}
        )

        spaces_data = [
            # --- Top Left: Meeting Room ---
            {
                'name': 'Meeting Room A',
                'zone': Space.Zone.PRIVATE_ROOM,
                'pricing_plan': meeting_plan,
                'grid_row': 1, 'grid_col': 1, 'grid_row_span': 4, 'grid_col_span': 4
            },
            
            # --- Top Right: Private Offices ---
            {
                'name': 'Office 101',
                'zone': Space.Zone.PRIVATE_ROOM,
                'pricing_plan': private_plan,
                'grid_row': 1, 'grid_col': 9, 'grid_row_span': 2, 'grid_col_span': 2
            },
            {
                'name': 'Office 102',
                'zone': Space.Zone.PRIVATE_ROOM,
                'pricing_plan': private_plan,
                'grid_row': 1, 'grid_col': 11, 'grid_row_span': 2, 'grid_col_span': 2
            },
            {
                'name': 'Office 103',
                'zone': Space.Zone.PRIVATE_ROOM,
                'pricing_plan': private_plan,
                'grid_row': 3, 'grid_col': 9, 'grid_row_span': 2, 'grid_col_span': 4
            },

            # --- Center: Long Tables (Zone B) ---
            # Central Long Table (Vertical)
            {
                'name': 'Long Table C1',
                'zone': Space.Zone.LONG_TABLE,
                'pricing_plan': standard_plan,
                'grid_row': 5, 'grid_col': 6, 'grid_row_span': 4, 'grid_col_span': 1
            },
            # Left Flank
            {
                'name': 'Desk L1', 'zone': Space.Zone.LONG_TABLE, 'pricing_plan': standard_plan,
                'grid_row': 5, 'grid_col': 4, 'grid_row_span': 1, 'grid_col_span': 2
            },
            {
                'name': 'Desk L2', 'zone': Space.Zone.LONG_TABLE, 'pricing_plan': standard_plan,
                'grid_row': 6, 'grid_col': 4, 'grid_row_span': 1, 'grid_col_span': 2
            },
            # Right Flank
            {
                'name': 'Desk R1', 'zone': Space.Zone.LONG_TABLE, 'pricing_plan': standard_plan,
                'grid_row': 5, 'grid_col': 7, 'grid_row_span': 1, 'grid_col_span': 2
            },
            {
                'name': 'Desk R2', 'zone': Space.Zone.LONG_TABLE, 'pricing_plan': standard_plan,
                'grid_row': 6, 'grid_col': 7, 'grid_row_span': 1, 'grid_col_span': 2
            },

            # --- Bottom Left: Cafe/Classroom Seating ---
            # Row 9
            {'name': 'C-01', 'zone': Space.Zone.CLASSROOM, 'pricing_plan': standard_plan, 'grid_row': 9, 'grid_col': 1, 'grid_row_span': 1, 'grid_col_span': 1},
            {'name': 'C-02', 'zone': Space.Zone.CLASSROOM, 'pricing_plan': standard_plan, 'grid_row': 9, 'grid_col': 2, 'grid_row_span': 1, 'grid_col_span': 1},
            {'name': 'C-03', 'zone': Space.Zone.CLASSROOM, 'pricing_plan': standard_plan, 'grid_row': 9, 'grid_col': 3, 'grid_row_span': 1, 'grid_col_span': 1},
            
            # Row 10
            {'name': 'C-04', 'zone': Space.Zone.CLASSROOM, 'pricing_plan': standard_plan, 'grid_row': 10, 'grid_col': 1, 'grid_row_span': 1, 'grid_col_span': 1},
            {'name': 'C-05', 'zone': Space.Zone.CLASSROOM, 'pricing_plan': standard_plan, 'grid_row': 10, 'grid_col': 2, 'grid_row_span': 1, 'grid_col_span': 1},
            {'name': 'C-06', 'zone': Space.Zone.CLASSROOM, 'pricing_plan': standard_plan, 'grid_row': 10, 'grid_col': 3, 'grid_row_span': 1, 'grid_col_span': 1},

             # --- Bottom Right: Cafe Bar Area ---
            {
                'name': 'Cafe Bar',
                'zone': Space.Zone.CLASSROOM, # Just for display
                'pricing_plan': None, # Not bookable usually
                'grid_row': 9, 'grid_col': 9, 'grid_row_span': 3, 'grid_col_span': 3
            },
        ]

        # Clear existing spaces to avoid duplicates
        Space.objects.all().delete()

        for data in spaces_data:
            Space.objects.create(**data)

        self.stdout.write(self.style.SUCCESS('Successfully seeded spaces!'))
