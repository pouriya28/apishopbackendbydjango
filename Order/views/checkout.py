from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from rest_framework import permissions, status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from Cart.models import Cart
from Products.models import Product

from ..models.order import Order
from ..models.order_item import OrderItem
from ..serializers.order import OrderCreateSerializer, OrderReadSerializer


class CheckoutViewSet(GenericViewSet):
    """مدیریت فرآیند حساس تسویه حساب"""

    permission_classes = [permissions.IsAuthenticated]
    serializer_class = OrderCreateSerializer

    @action(detail=False, methods=["post"], url_path="payment")
    def checkout(self, request):
        # ۱. یافتن سبد خرید با قفل کردن (Pessimistic Locking)
        cart = Cart.objects.filter(user=request.user, is_active=True).first()
        if not cart or not cart.items.exists():
            return Response(
                {"detail": "سبد خرید شما خالی است."}, status=status.HTTP_400_BAD_REQUEST
            )

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            with transaction.atomic():
                # ۲. ایجاد سفارش اصلی
                order = serializer.save(user=request.user)

                # ۳. پردازش آیتم‌ها (بهینه شده با select_related)
                cart_items = cart.items.select_related("product").select_for_update()

                for cart_item in cart_items:
                    product = cart_item.product
                    # قفل کردن ردیف محصول برای جلوگیری از خرید همزمان بیش از موجودی
                    product = Product.objects.select_for_update().get(id=product.id)

                    if product.stock < cart_item.quantity:
                        raise ValidationError(f"موجودی {product.name} کافی نیست.")

                    # ثبت آیتم و کسر از انبار
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        quantity=cart_item.quantity,
                        price=product.price,
                    )
                    product.stock -= cart_item.quantity
                    product.save(update_fields=["stock"])

                # ۴. غیرفعال‌سازی سبد خرید
                cart.is_active = False
                cart.save(update_fields=["is_active"])

                read_serializer = OrderReadSerializer(
                    order, context={"request": request}
                )
                return Response(read_serializer.data, status=status.HTTP_201_CREATED)

        except (DjangoValidationError, ValidationError) as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception:
            return Response(
                {"detail": "خطای غیرمنتظره در سرور رخ داد."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
