import pandas as pd
from django.core.management.base import BaseCommand
from cafe.models import MenuCategory, MenuItem

class Command(BaseCommand):
    help = 'Import menu items from ODS file'

    def add_arguments(self, parser):
        parser.add_argument('file_path', type=str, help='Path to the ODS file')

    def handle(self, *args, **options):
        file_path = options['file_path']
        self.stdout.write(f"Reading file: {file_path}")

        try:
            df = pd.read_excel(file_path, engine="odf")
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error reading file: {e}"))
            return

        # The first category is the first column header
        first_cat_name = str(df.columns[0]).strip()
        
        category_order = 0
        current_category, created = MenuCategory.objects.get_or_create(name=first_cat_name)
        current_category.order = category_order
        current_category.save()
        
        if created:
            self.stdout.write(self.style.SUCCESS(f"Created category: {current_category.name}"))
        else:
            self.stdout.write(f"Found category: {current_category.name}")

        item_count = 0

        for index, row in df.iterrows():
            name_val = row.iloc[0]
            price_val = row.iloc[1]

            if pd.isna(name_val):
                continue

            # Check if it's a category (Price is NaN)
            if pd.isna(price_val):
                # It's a new category
                category_order += 1
                cat_name = str(name_val).strip()
                current_category, created = MenuCategory.objects.get_or_create(name=cat_name)
                current_category.order = category_order
                current_category.save()
                if created:
                    self.stdout.write(self.style.SUCCESS(f"Created category: {cat_name}"))
                else:
                    self.stdout.write(f"Found category: {cat_name}")
            else:
                # It's an item
                item_name = str(name_val).strip()
                try:
                    price = int(price_val)
                except (ValueError, TypeError):
                    self.stdout.write(self.style.WARNING(f"Invalid price for {item_name}: {price_val}"))
                    continue
                
                item, created = MenuItem.objects.get_or_create(
                    category=current_category,
                    name=item_name,
                    defaults={'price': price}
                )
                if not created:
                    item.price = price
                    item.save()
                
                item_count += 1
        
        self.stdout.write(self.style.SUCCESS(f"Successfully processed {item_count} items"))
