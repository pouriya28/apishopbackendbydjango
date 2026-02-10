# Order/models/order_item.py
import uuid
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models

from Products.models import Product

from .order import Order


class OrderItem(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(
        Product, on_delete=models.SET_NULL, null=True, blank=True
    )

    # Snapshots
    product_id_snapshot = models.UUIDField()
    product_name = models.CharField(max_length=255)
    product_slug = models.SlugField(max_length=255, blank=True, null=True)
    price = models.DecimalField(
        max_digits=20, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    discount_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    product_image_url = models.URLField(max_length=500, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["order", "product_id_snapshot"]
        verbose_name = "آیتم سفارش"

    def save(self, *args, **kwargs):
        if not self.pk:  # فقط هنگام ساخت
            if self.order.status != Order.Status.PENDING:
                raise ValidationError("نمی‌توان به سفارش پرداخت شده آیتم اضافه کرد.")

            if self.product:
                self.product_id_snapshot = self.product.id
                self.product_name = self.product.name
                self.product_slug = self.product.slug
                self.price = self.product.final_price
                self.discount_percentage = (
                    getattr(self.product, "discount_percentage", 0) or 0
                )

                if hasattr(self.product, "cover_image") and self.product.cover_image:
                    try:
                        self.product_image_url = self.product.cover_image.image.url
                    except:
                        pass

        super().save(*args, **kwargs)
