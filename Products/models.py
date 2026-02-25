# Products/models.py
from django.db import models
from django.urls import reverse
from slugify import slugify

# کتابخانه خارجی


class Category(models.Model):
    name = models.CharField("نام دسته‌بندی", max_length=100, unique=True)
    slug = models.SlugField(
        "نامک انگلیسی دسته‌بندی", max_length=100, unique=True, blank=True
    )
    slug_fa = models.SlugField(
        "نامک فارسی دسته‌بندی", max_length=100, unique=True, blank=True
    )

    class Meta:
        verbose_name = "دسته‌بندی"
        verbose_name_plural = "دسته‌بندی‌ها"
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        if not self.slug_fa:
            self.slug_fa = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        # URL با slug انگلیسی
        return reverse("category_detail", kwargs={"slug": self.slug})


class Product(models.Model):
    category = models.ForeignKey(
        Category,
        verbose_name="دسته‌بندی",
        on_delete=models.SET_NULL,
        null=True,
        related_name="products",
    )
    name = models.CharField("نام محصول", max_length=200, unique=True)
    slug = models.SlugField(
        "نامک انگلیسی محصول", max_length=200, unique=True, blank=True
    )
    slug_fa = models.SlugField(
        "نامک فارسی محصول", max_length=200, unique=True, blank=True
    )
    description = models.TextField("توضیحات", blank=True)
    price = models.IntegerField("قیمت")
    stock = models.PositiveIntegerField("موجودی", default=0)
    available = models.BooleanField("قابل فروش", default=True)
    created_at = models.DateTimeField("تاریخ ایجاد", auto_now_add=True)
    updated_at = models.DateTimeField("تاریخ بروزرسانی", auto_now=True)
    is_special = models.BooleanField("محصول ویژه", default=False)
    discount_percentage = models.PositiveSmallIntegerField("درصد تخفیف", default=0)
    cover_image = models.ForeignKey(
        "ProductImage",
        verbose_name="تصویر شاخص",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="product_cover",
    )

    class Meta:
        verbose_name = "محصول"
        verbose_name_plural = "محصولات"
        ordering = ["name"]

    @property
    def final_price(self):
        """محاسبه و برگرداندن قیمت نهایی پس از اعمال تخفیف"""
        # شرط منطقی در داخل متد اعمال می‌شود
        if self.is_special and self.discount_percentage > 0:
            discount_amount = self.price * (self.discount_percentage / 100)
            return int(self.price - discount_amount)
        return self.price

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        if not self.slug_fa:
            self.slug_fa = slugify(self.name, allow_unicode=True)
        if self.stock == 0:
            self.available = False    
        super().save(*args, **kwargs)
        if not self.cover_image:
            main_image = self.gallery_images.filter(is_main=True).first()
            if main_image:
                self.cover_image = main_image
                Product.objects.filter(pk=self.pk).update(cover_image=main_image)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        # URL با slug انگلیسی
        return reverse("product_detail", kwargs={"slug": self.slug})


# models.py


class ProductImage(models.Model):
    product = models.ForeignKey(
        "Product",
        verbose_name="محصول",
        on_delete=models.CASCADE,  # اگر محصول حذف شد، تصاویرش هم حذف شوند
        related_name="gallery_images",  # نامی که از طریق محصول قابل دسترسی باشد: product.gallery_images.all()
    )
    image = models.ImageField("تصویر گالری", upload_to="products/gallery/")
    caption = models.CharField("توضیح مختصر تصویر", max_length=255, blank=True)
    is_main = models.BooleanField("تصویر اصلی (شاخص)", default=False)
    order = models.PositiveIntegerField("ترتیب نمایش", default=0, blank=True, null=True)

    class Meta:
        verbose_name = "تصویر گالری"
        verbose_name_plural = "گالری تصاویر"
        ordering = ["order"]

    def __str__(self):
        return f"تصویر گالری برای {self.product.name}"


# models.py


class ProductVideo(models.Model):
    product = models.ForeignKey(
        "Product",
        verbose_name="محصول",
        on_delete=models.CASCADE,
        related_name="videos",  # نامی که از طریق محصول قابل دسترسی باشد: product.videos.all()
    )
    title = models.CharField("عنوان ویدیو", max_length=150)
    # لینک ویدیو (مثلاً embed link یوتیوب یا آپارات)
    video_url = models.URLField("لینک ویدیو (Embed URL)")
    is_active = models.BooleanField("فعال", default=True)
    order = models.PositiveIntegerField("ترتیب نمایش", default=0, blank=True, null=True)

    class Meta:
        verbose_name = "ویدیوی محصول"
        verbose_name_plural = "ویدیوهای محصول"
        ordering = ["order"]

    def __str__(self):
        return f"ویدیو {self.title} برای {self.product.name}"
