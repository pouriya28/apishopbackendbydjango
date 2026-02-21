import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Cart(models.Model):
    """سبد خرید (کاربر عضو یا مهمان)"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="carts",
        null=True,
        blank=True,
        verbose_name="کاربر",
    )

    session_key = models.CharField(
        max_length=40,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="کلید نشست",
    )

    is_active = models.BooleanField(default=True, verbose_name="سبد فعال")

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="زمان ایجاد")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="زمان بروزرسانی")

    class Meta:
        verbose_name = "سبد خرید"
        verbose_name_plural = "سبدهای خرید"
        indexes = [
            models.Index(fields=["user"]),
            models.Index(fields=["session_key"]),
            models.Index(fields=["is_active"]),
        ]

    def __str__(self):
        owner = self.user if self.user else "مهمان"
        return f"سبد {self.id} - {owner}"

    @property
    def total_price(self):
        return sum(item.total_price for item in self.items.all())

    @property
    def total_items_count(self):
        return sum(item.quantity for item in self.items.all())


class CartItem(models.Model):
    """آیتم داخل سبد خرید"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="سبد خرید",
    )

    product = models.ForeignKey(
        "Products.Product",
        on_delete=models.CASCADE,
        verbose_name="محصول",
    )

    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        verbose_name="تعداد",
    )

    price_at_addition = models.DecimalField(
        max_digits=20,
        decimal_places=2,
        editable=False,
        verbose_name="قیمت در زمان افزودن",
    )

    class Meta:
        verbose_name = "آیتم سبد"
        verbose_name_plural = "آیتم‌های سبد"
        constraints = [
            models.UniqueConstraint(
                fields=["cart", "product"],
                name="unique_product_per_cart",
            )
        ]

    # @property
    # def total_price(self):
    #     return self.quantity * self.price_at_addition
    @property
    def total_price(self):
        # استفاده از 0 به عنوان مقدار پیش‌فرض برای جلوگیری از ارور محاسباتی
        price = self.price_at_addition or 0
        return self.quantity * price
    def clean(self):
        if self.quantity > self.product.stock:
            raise ValidationError(
                {"quantity": f"موجودی کافی نیست. موجودی فعلی: {self.product.stock}"}
            )

    # def save(self, *args, **kwargs):
    #     if not self.price_at_addition:
    #         # همیشه از final_price استفاده کن
    #         self.price_at_addition = self.product.final_price

    #     self.full_clean()
    #     super().save(*args, **kwargs)
    def save(self, *args, **kwargs):
        if not self.price_at_addition:
            # دریافت قیمت نهایی از مدل محصول
            final_price = getattr(self.product, 'final_price', None)
            
            # اگر قیمت پیدا نشد یا صفر بود، خطا بده
            if final_price is None or final_price <= 0:
                raise ValidationError(
                    f"محصول '{self.product.name}' قیمت معتبری ندارد و نمی‌تواند به سبد اضافه شود."
                )
            self.price_at_addition = final_price

        self.full_clean()
        super().save(*args, **kwargs)


    def __str__(self):
        return f"{self.product.name} × {self.quantity}"
