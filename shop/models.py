from django.db import models
from decimal import Decimal
from datetime import date


class Product(models.Model):
    name = models.CharField(max_length=200)
    price = models.PositiveIntegerField()

    def __str__(self):
        return self.name


class Purchase(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    person = models.CharField(max_length=200)
    address = models.CharField(max_length=200)
    birth_date = models.DateField(null=True, blank=True)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )
    date = models.DateTimeField(auto_now_add=True)

    def calculate_price(self):
        today = date.today()

        if (
            self.birth_date
            and self.birth_date.month == today.month
            and self.birth_date.day == today.day
        ):
            return (Decimal(self.product.price) * Decimal('0.90')).quantize(
                Decimal('0.01')
            )

        return Decimal(self.product.price)