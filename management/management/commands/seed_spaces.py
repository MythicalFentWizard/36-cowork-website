from django.core.management.base import BaseCommand
from management.models import Space, PricingPlan

class Command(BaseCommand):
    help = 'Seeds the database with spaces matching the detailed floor plan (Updated)'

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

        spaces_data = []

        # --- Top Left: Private Rooms ---
        # Room 1 (Corner) - Large
        spaces_data.append({
            'name': 'Meeting Room A', 'zone': Space.Zone.PRIVATE_ROOM, 'pricing_plan': meeting_plan,
            'grid_row': 1, 'grid_col': 1, 'grid_row_span': 6, 'grid_col_span': 4
        })
        # Room 2 (Next to it)
        spaces_data.append({
            'name': 'Meeting Room B', 'zone': Space.Zone.PRIVATE_ROOM, 'pricing_plan': meeting_plan,
            'grid_row': 1, 'grid_col': 5, 'grid_row_span': 6, 'grid_col_span': 3
        })
        # Note: Office 101 removed from grid_row 7

        # --- Top Right: Offices/Stairs Area ---
        # Small offices top right
        spaces_data.append({
            'name': 'Office 201', 'zone': Space.Zone.PRIVATE_ROOM, 'pricing_plan': private_plan,
            'grid_row': 1, 'grid_col': 9, 'grid_row_span': 3, 'grid_col_span': 2
        })
        spaces_data.append({
            'name': 'Office 202', 'zone': Space.Zone.PRIVATE_ROOM, 'pricing_plan': private_plan,
            'grid_row': 1, 'grid_col': 11, 'grid_row_span': 3, 'grid_col_span': 2
        })
        
        # --- Center Hall: Long Tables ---
        # Left side tables (Vertical blocks)
        spaces_data.append({
            'name': 'T-Left-1', 'zone': Space.Zone.LONG_TABLE, 'pricing_plan': standard_plan,
            'grid_row': 12, 'grid_col': 1, 'grid_row_span': 2, 'grid_col_span': 3
        })
        spaces_data.append({
            'name': 'T-Left-2', 'zone': Space.Zone.LONG_TABLE, 'pricing_plan': standard_plan,
            'grid_row': 15, 'grid_col': 1, 'grid_row_span': 2, 'grid_col_span': 3
        })
        spaces_data.append({
            'name': 'T-Left-3', 'zone': Space.Zone.LONG_TABLE, 'pricing_plan': standard_plan,
            'grid_row': 18, 'grid_col': 1, 'grid_row_span': 2, 'grid_col_span': 3
        })

        # Center Long Table (The "Catwalk")
        spaces_data.append({
            'name': 'T-Center-Main', 'zone': Space.Zone.LONG_TABLE, 'pricing_plan': standard_plan,
            'grid_row': 12, 'grid_col': 5, 'grid_row_span': 8, 'grid_col_span': 2
        })

        # Right side tables
        spaces_data.append({
            'name': 'T-Right-1', 'zone': Space.Zone.LONG_TABLE, 'pricing_plan': standard_plan,
            'grid_row': 12, 'grid_col': 8, 'grid_row_span': 2, 'grid_col_span': 3
        })
        spaces_data.append({
            'name': 'T-Right-2', 'zone': Space.Zone.LONG_TABLE, 'pricing_plan': standard_plan,
            'grid_row': 15, 'grid_col': 8, 'grid_row_span': 2, 'grid_col_span': 3
        })
        spaces_data.append({
            'name': 'T-Right-3', 'zone': Space.Zone.LONG_TABLE, 'pricing_plan': standard_plan,
            'grid_row': 18, 'grid_col': 8, 'grid_row_span': 2, 'grid_col_span': 3
        })

        # --- Bottom Hall: Individual Desks (Classroom Style) ---
        # Grid of 4x3 desks
        row_start = 21
        for r in range(3): # 3 rows
            current_row = row_start + (r * 2) # Spaced out
            for c in range(4): # 4 cols
                current_col = 1 + (c * 2) # Spaced out columns: 1, 3, 5, 7
                spaces_data.append({
                    'name': f'D-{r+1}-{c+1}', 
                    'zone': Space.Zone.CLASSROOM, 
                    'pricing_plan': standard_plan,
                    'grid_row': current_row, 
                    'grid_col': current_col, 
                    'grid_row_span': 1, 
                    'grid_col_span': 1
                })

        # Note: Cafe Bar removed from grid_row 20, grid_col 10

        # Clear existing spaces to avoid duplicates
        Space.objects.all().delete()

        for data in spaces_data:
            Space.objects.create(**data)

        self.stdout.write(self.style.SUCCESS(f'Successfully re-seeded {len(spaces_data)} spaces (removed Cafe Bar and Office 101).'))
