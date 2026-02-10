# Dashboard/serializers/address.py
from django.db import transaction
from rest_framework import serializers

from accounts.models.address import Address


class AddressReadSerializer(serializers.ModelSerializer):
    """فقط نمایش آدرس‌ها"""

    class Meta:
        model = Address
        fields = [
            "id",
            "tag_name",
            "full_name",
            "phone_number",
            "province",
            "city",
            "address",
            "postal_code",
            "is_default",
        ]


class AddressCreateUpdateSerializer(serializers.ModelSerializer):
    """ایجاد و ویرایش آدرس توسط کاربر"""

    class Meta:
        model = Address
        fields = [
            "tag_name",
            "full_name",
            "phone_number",
            "province",
            "city",
            "address",
            "postal_code",
            "is_default",
        ]

    def validate_phone_number(self, value):
        """اعتبارسنجی شماره تلفن (اختیاری)"""
        if not value.isdigit():
            raise serializers.ValidationError("شماره تلفن باید فقط شامل اعداد باشد.")
        if len(value) < 10:
            raise serializers.ValidationError("شماره تلفن معتبر نیست.")
        return value

    def create(self, validated_data):
        """ایجاد آدرس جدید"""
        user = self.context["request"].user
        is_default = validated_data.get("is_default", False)

        with transaction.atomic():
            # منطق هوشمند: اگر کاربر هیچ آدرسی ندارد، اولین آدرس حتما پیش‌فرض شود
            if not Address.objects.filter(user=user).exists():
                validated_data["is_default"] = True

            # اگر کاربر آدرس دارد و این را پیش‌فرض کرده، بقیه را فالس کن
            elif is_default:
                Address.objects.filter(user=user, is_default=True).update(
                    is_default=False
                )

            return Address.objects.create(user=user, **validated_data)

    def update(self, instance, validated_data):
        """ویرایش آدرس"""
        user = self.context["request"].user
        is_default = validated_data.get("is_default")

        with transaction.atomic():
            # اگر کاربر می‌خواهد این آدرس را پیش‌فرض کند، بقیه را از پیش‌فرض خارج کن
            if is_default:
                Address.objects.filter(user=user, is_default=True).exclude(
                    id=instance.id
                ).update(is_default=False)

            # استفاده از متد استاندارد والد برای ذخیره تغییرات
            return super().update(instance, validated_data)
