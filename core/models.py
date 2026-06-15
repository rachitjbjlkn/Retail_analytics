from django.db import models

class Transaction(models.Model):
    transaction_id = models.IntegerField(unique=True)
    transaction_time = models.DateTimeField()
    item_code = models.CharField(max_length=20)
    item_description = models.CharField(max_length=200)
    number_of_items_purchased = models.IntegerField()
    cost_per_item = models.FloatField()
    country = models.CharField(max_length=100)

    @property
    def total_sales_value(self):
        return round(self.number_of_items_purchased * self.cost_per_item, 2)

    def __str__(self):
        return f"TXN-{self.transaction_id} | {self.item_description}"

    class Meta:
        ordering = ['-transaction_time']
