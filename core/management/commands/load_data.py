import csv, os
from django.core.management.base import BaseCommand
from django.utils.dateparse import parse_datetime
from core.models import Transaction

class Command(BaseCommand):
    help = 'Load retail CSV data into DB'

    def handle(self, *args, **kwargs):
        Transaction.objects.all().delete()
        csv_path = os.path.join(os.path.dirname(__file__), '/home/claude/retail_data.csv')
        batch = []
        with open(csv_path) as f:
            reader = csv.DictReader(f)
            for row in reader:
                batch.append(Transaction(
                    transaction_id=int(row['TransactionID']),
                    transaction_time=parse_datetime(row['TransactionTime']),
                    item_code=row['ItemCode'],
                    item_description=row['ItemDescription'],
                    number_of_items_purchased=int(row['NumberOfItemsPurchased']),
                    cost_per_item=float(row['CostPerItem']),
                    country=row['Country'],
                ))
        Transaction.objects.bulk_create(batch)
        self.stdout.write(self.style.SUCCESS(f'Loaded {len(batch)} transactions'))
