from django.db import transaction
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from accounts.models.address import Address
from Dashboard.serializers.address import (
    AddressCreateUpdateSerializer,
    AddressReadSerializer,
)


class UserAddressViewSet(viewsets.ModelViewSet):
    """
    مدیریت آدرس‌های کاربر در داشبورد.
    امنیت: فیلتر بر اساس request.user در سطح دیتابیس.
    """

    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # فقط آدرس‌های متعلق به خود کاربر
        return Address.objects.filter(user=self.request.user).order_by(
            "-is_default", "-id"
        )

    def get_serializer_class(self):
        if self.action in ["list", "retrieve"]:
            return AddressReadSerializer
        return AddressCreateUpdateSerializer

    @action(detail=True, methods=["post"], url_path="set-default")
    def set_default(self, request, pk=None):
        """تبدیل یک آدرس به آدرس پیش‌فرض"""
        address = self.get_object()  # به صورت خودکار 404 می‌دهد اگر آدرس مال کاربر نباشد

        with transaction.atomic():
            # حذف وضعیت پیش‌فرض از تمام آدرس‌های دیگر کاربر
            Address.objects.filter(user=request.user, is_default=True).update(
                is_default=False
            )

            # ست کردن این آدرس به عنوان پیش‌فرض
            address.is_default = True
            address.save(update_fields=["is_default"])

        # بازگرداندن اطلاعات آدرس به‌روز شده
        serializer = AddressReadSerializer(address)
        return Response(serializer.data, status=status.HTTP_200_OK)
