from django.db import models
from django.core.exceptions import ValidationError


class Product(models.Model):
    name = models.CharField(max_length=200)
    buying_price = models.DecimalField(max_digits=10, decimal_places=2)
    selling_price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    low_stock_limit = models.PositiveIntegerField(default=5)
    created_at = models.DateTimeField(auto_now_add=True)
    image = models.ImageField(upload_to="products/", blank=True, null=True)
    is_active = models.BooleanField(default=True)
    def __str__(self):
        return self.name

    @property
    def profit_per_unit(self):
        return self.selling_price - self.buying_price

    @property
    def is_low_stock(self):
        return self.stock <= self.low_stock_limit
class Sale(models.Model):
    date = models.DateTimeField(auto_now_add=True)
    customer_name = models.CharField(max_length=200, blank=True)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    @property
    def total(self):
        return sum(item.line_total for item in self.items.all())

    @property
    def balance(self):
        return self.total - self.amount_paid


    def __str__(self):
        return f"Sale #{self.id} - {self.date:%Y-%m-%d}"


class SaleItem(models.Model):
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='sale_items')
    quantity = models.PositiveIntegerField()
    selling_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True)
    buying_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, editable=False)

    def clean(self):
        if self.pk is None and self.product_id and self.quantity:
            if self.quantity > self.product.stock:
                raise ValidationError(
                    f"Not enough stock. Only {self.product.stock} left."
                )

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        if self.selling_price is None:
            self.selling_price = self.product.selling_price
        if self.buying_price is None:
            self.buying_price = self.product.buying_price
        super().save(*args, **kwargs)
        if is_new:
            self.product.stock -= self.quantity
            self.product.save()

    @property
    def line_total(self):
        return self.quantity * self.selling_price

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"