# Order/views/checkout.py

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.core.exceptions import ValidationError as DjangoValidationError

from rest_framework import permissions, status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

# ایمپورت مدل‌ها
from Cart.models import Cart
from Products.models import Product
from accounts.models.address import Address  # مسیر مدل آدرس
from ..models.order import Order
from ..models.order_item import OrderItem

# ایمپورت سریالایزرها
from ..serializers.order import (
    OrderCreateSerializer, 
    OrderCheckoutSerializer
)


class CheckoutViewSet(GenericViewSet):
    """مدیریت فرآیند تسویه حساب با استفاده از ID آدرس"""
    
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        # استفاده از سریالایزر مخصوص دریافت address_id برای این اکشن
        if self.action == 'checkout':
            return OrderCheckoutSerializer
        return OrderCreateSerializer

    @action(detail=False, methods=["post"], url_path="payment")
    def checkout(self, request):
        # ۱. اعتبارسنجی ورودی با استفاده از استاندارد DRF
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        address_id = serializer.validated_data['address_id']

        # ۲. یافتن آدرس معتبر کاربر از دیتابیس (امنیت مالکیت آدرس)
        user_address = get_object_or_404(Address, id=address_id, user=request.user)

        # ۳. یافتن سبد خرید فعال
        cart = Cart.objects.filter(user=request.user, is_active=True).first()
        if not cart or not cart.items.exists():
            return Response(
                {"detail": "سبد خرید شما خالی است."}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            with transaction.atomic():
                # ۴. ایجاد سفارش با استفاده از اطلاعات آدرسِ تایید شده
                order = Order.objects.create(
                    user=request.user,
                    full_name=user_address.full_name,
                    phone_number=user_address.phone_number,
                    province=user_address.province,
                    city=user_address.city,
                    address=user_address.address,
                    postal_code=user_address.postal_code,
                    ip_address=self._get_client_ip(request)
                )

                # ۵. پردازش آیتم‌ها و کنترل موجودی (Pessimistic Locking)
                cart_items = cart.items.select_related("product").select_for_update()
                for cart_item in cart_items:
                    product = cart_item.product
                    if product.stock < cart_item.quantity:
                        raise ValidationError(f"موجودی {product.name} کافی نیست.")

                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        product_id_snapshot=product.id,  # ✅ اضافه شد
                        product_name=product.name,      # ✅ اضافه شد
                        product_slug=product.slug,      # ✅ اضافه شد
                        price=product.price, # یا product.final_price اگر تخفیف اعمال شده
                        quantity=cart_item.quantity,
                        discount_percentage=getattr(product, "discount_percentage", 0) or 0, # ✅ اضافه شد
                        product_image_url=product.cover_image.image.url if hasattr(product, 'cover_image') and product.cover_image else None
                    )
                    product.stock -= cart_item.quantity
                    product.save(update_fields=["stock"])

                # ۶. غیرفعال‌سازی سبد خرید
                cart.is_active = False
                cart.save(update_fields=["is_active"])

                # ۷. تولید لینک پرداخت (اتصال به درگاه)
                payment_url = request.build_absolute_uri(
                    reverse("start_payment", kwargs={"order_id": order.id})
                )

                return Response({
                    "order_id": order.id,
                    "payment_url": payment_url,
                    "message": "سفارش با موفقیت ثبت شد."
                }, status=status.HTTP_201_CREATED)

        except (DjangoValidationError, ValidationError) as e:
                    # استخراج پیام خطا به صورت خوانا
                    if hasattr(e, 'message_dict'):
                        error_detail = e.message_dict
                    elif hasattr(e, 'detail'):
                        error_detail = e.detail
                    else:
                        error_detail = str(e)
                    
                    print(f"❌ Validation Error Detail: {error_detail}")
                    
                    return Response(
                        {"detail": error_detail}, 
                        status=status.HTTP_400_BAD_REQUEST
                    )
        except Exception as e:
            print(f"Checkout Error: {str(e)}")
            return Response(
                {"detail": "خطای غیرمنتظره در سرور رخ داد."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    def _get_client_ip(self, request):
        """متد کمکی برای دریافت IP واقعی کاربر"""
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            return x_forwarded_for.split(",")[0]
        return request.META.get("REMOTE_ADDR")

       
