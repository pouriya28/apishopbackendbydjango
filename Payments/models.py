import uuid

from django.db import models

from Order.models.order import Order


class Transaction(models.Model):
    STATUS_CHOICES = [
        ("pending", "در انتظار پرداخت"),
        ("success", "موفق"),
        ("failed", "ناموفق"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="transactions"
    )
    amount = models.DecimalField(max_digits=12, decimal_places=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")
    authority = models.CharField(
        max_length=100, blank=True, null=True
    )  # کد پیگیری فرضی بانک
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"تراکنش {self.id} - {self.status}"
