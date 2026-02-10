# Order/models/order.py
import secrets
import uuid
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import IntegrityError, models, transaction
from django.db.models import DecimalField, ExpressionWrapper, F, Sum
from django.utils import timezone


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "در انتظار پرداخت"
        PAID = "paid", "پرداخت شده"
        PROCESSING = "processing", "در حال پردازش"
        SHIPPED = "shipped", "ارسال شده"
        DELIVERED = "delivered", "تحویل داده شده"
        CANCELED = "canceled", "لغو شده"
        FAILED = "failed", "پرداخت ناموفق"
        REFUNDED = "refunded", "بازگشت وجه"

    ALLOWED_TRANSITIONS = {
        Status.PENDING: [Status.PAID, Status.CANCELED, Status.FAILED],
        Status.PAID: [Status.PROCESSING, Status.REFUNDED, Status.CANCELED],
        Status.PROCESSING: [Status.SHIPPED, Status.CANCELED],
        Status.SHIPPED: [Status.DELIVERED],
        Status.FAILED: [Status.PENDING],
    }

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order_number = models.CharField(
        max_length=32, unique=True, editable=False, db_index=True
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="orders"
    )

    # اطلاعات گیرنده
    full_name = models.CharField(max_length=255, verbose_name="نام و نام خانوادگی")
    phone_number = models.CharField(
        max_length=15,
        validators=[RegexValidator(r"^(\+98|0)?9\d{9}$")],
        verbose_name="شماره تماس",
    )
    email = models.EmailField(blank=True, null=True, verbose_name="ایمیل")
    province = models.CharField(max_length=100, verbose_name="استان")
    city = models.CharField(max_length=100, verbose_name="شهر")
    address = models.TextField(verbose_name="نشانی")
    postal_code = models.CharField(
        max_length=10, validators=[RegexValidator(r"^\d{10}$")], verbose_name="کد پستی"
    )

    # مبالغ
    discount_amount = models.DecimalField(
        max_digits=10, decimal_places=2, default=0, verbose_name="مبلغ تخفیف"
    )
    shipping_cost = models.DecimalField(
        max_digits=10, decimal_places=2, default=0, verbose_name="هزینه ارسال"
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
        verbose_name="وضعیت",
    )

    # پرداخت و امنیت
    payment_method = models.CharField(
        max_length=50, blank=True, null=True, verbose_name="روش پرداخت"
    )
    payment_tracking_code = models.CharField(
        max_length=100, blank=True, null=True, unique=True, verbose_name="کد رهگیری"
    )
    paid_at = models.DateTimeField(blank=True, null=True, verbose_name="زمان پرداخت")
    ip_address = models.GenericIPAddressField(
        blank=True, null=True, verbose_name="آی‌پی کاربر"
    )

    # تاریخ‌ها
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ثبت")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاریخ ویرایش")
    shipped_at = models.DateTimeField(blank=True, null=True, verbose_name="زمان ارسال")
    delivered_at = models.DateTimeField(
        blank=True, null=True, verbose_name="زمان تحویل"
    )
    canceled_at = models.DateTimeField(blank=True, null=True, verbose_name="زمان لغو")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "سفارش"
        verbose_name_plural = "سفارشات"

    def __str__(self):
        return f"سفارش {self.order_number}"

    @property
    def total_price(self):
        total = self.items.aggregate(
            total=Sum(
                ExpressionWrapper(
                    F("price") * F("quantity"), output_field=DecimalField()
                )
            )
        )["total"]
        return total or Decimal("0")

    @property
    def final_amount(self):
        return max(
            self.total_price - self.discount_amount + self.shipping_cost, Decimal("0")
        )

    def can_transition_to(self, new_status):
        return new_status in self.ALLOWED_TRANSITIONS.get(self.status, [])

    @transaction.atomic
    def change_status(self, new_status, user=None, note=None):
        from .status_history import OrderStatusHistory

        if not self.can_transition_to(new_status):
            raise ValidationError(
                f"تغییر وضعیت از {self.status} به {new_status} غیرمجاز است."
            )

        old_status = self.status
        self.status = new_status
        now = timezone.now()

        # منطق‌های زمانی
        if new_status == self.Status.PAID:
            self.paid_at = now
        elif new_status == self.Status.SHIPPED:
            self.shipped_at = now
        elif new_status == self.Status.DELIVERED:
            self.delivered_at = now
        elif new_status == self.Status.CANCELED:
            self.canceled_at = now
            # بازگشت محصول به انبار در صورت لغو
            for item in self.items.select_for_update().all():
                if item.product:
                    item.product.stock += item.quantity
                    item.product.save(update_fields=["stock"])

        self.save()

        OrderStatusHistory.objects.create(
            order=self,
            old_status=old_status,
            new_status=new_status,
            changed_by=user,
            note=note,
        )

    def save(self, *args, **kwargs):
        if not self.order_number:
            date_part = timezone.now().strftime("%Y%m%d")
            for _ in range(10):
                try:
                    self.order_number = (
                        f"ORD-{date_part}-{secrets.token_hex(4).upper()}"
                    )
                    super().save(*args, **kwargs)
                    return
                except IntegrityError:
                    continue
            raise IntegrityError("خطا در تولید شماره سفارش")
        super().save(*args, **kwargs)
