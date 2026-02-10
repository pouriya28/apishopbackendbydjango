from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.db import models
from django.db.models import Q


class UserManager(BaseUserManager):
    def create_user(self, email=None, phone=None, password=None, **extra_fields):
        if not email and not phone:
            raise ValueError("وارد کردن ایمیل یا شماره تلفن الزامی است")

        user = self.model(
            email=self.normalize_email(email) if email else None,
            phone=phone,
            **extra_fields,
        )

        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()

        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, **extra_fields):
        if not email:
            raise ValueError("سوپریوزر حتماً باید ایمیل داشته باشد")

        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        user = self.create_user(email=email, password=password, **extra_fields)

        if not user.username:
            user.username = "admin"
            user.save(update_fields=["username"])

        return user


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True, null=True, blank=True, verbose_name="ایمیل")
    phone = models.CharField(
        max_length=15, unique=True, null=True, blank=True, verbose_name="شماره تلفن"
    )
    username = models.CharField(
        max_length=150, unique=True, null=True, blank=True, verbose_name="نام کاربری"
    )

    is_active = models.BooleanField(default=True, verbose_name="فعال")
    is_staff = models.BooleanField(default=False, verbose_name="کارمند")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        verbose_name = "کاربر"
        verbose_name_plural = "کاربران"
        constraints = [
            models.CheckConstraint(
                # در جنگو 6، پارامتر 'check' به 'condition' تغییر یافته است
                condition=Q(email__isnull=False) | Q(phone__isnull=False),
                name="email_or_phone_required",
            )
        ]

    def __str__(self):
        return self.email or self.phone or f"User #{self.id}"
