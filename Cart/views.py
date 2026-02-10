from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Cart, CartItem
from .serializers import AddToCartSerializer, CartItemSerializer, CartSerializer


class CartViewSet(viewsets.GenericViewSet):
    """
    مدیریت سبد خرید
    - پشتیبانی از کاربر مهمان (session)
    - پشتیبانی از کاربر لاگین‌شده
    - سازگار با React SPA
    """

    permission_classes = [permissions.AllowAny]
    serializer_class = CartSerializer

    def _get_or_create_cart(self, request):
        """دریافت یا ایجاد سبد خرید فعال"""

        if request.user.is_authenticated:
            cart, _ = Cart.objects.get_or_create(
                user=request.user,
                is_active=True,
            )
            return cart

        if not request.session.session_key:
            request.session.create()

        session_key = request.session.session_key
        cart, _ = Cart.objects.get_or_create(
            session_key=session_key,
            user__isnull=True,
            is_active=True,
        )
        return cart

    def list(self, request):
        """مشاهده سبد خرید فعال"""
        cart = self._get_or_create_cart(request)
        serializer = CartSerializer(cart, context={"request": request})
        return Response(serializer.data)

    @action(detail=False, methods=["post"], url_path="add")
    def add_item(self, request):
        """افزودن محصول به سبد خرید"""
        cart = self._get_or_create_cart(request)
        serializer = AddToCartSerializer(data=request.data)

        serializer.is_valid(raise_exception=True)
        serializer.save(cart=cart)

        return Response(
            {"message": "محصول با موفقیت به سبد خرید اضافه شد"},
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["patch", "delete"], url_path="item")
    def manage_item(self, request, pk=None):
        """ویرایش تعداد یا حذف آیتم از سبد"""
        cart = self._get_or_create_cart(request)

        item = get_object_or_404(
            CartItem,
            id=pk,
            cart=cart,
        )

        if request.method == "DELETE":
            item.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)

        serializer = CartItemSerializer(
            item,
            data=request.data,
            partial=True,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data)

    @action(detail=False, methods=["post"], url_path="merge")
    def merge_cart(self, request):
        """ادغام سبد خرید مهمان با سبد کاربر پس از لاگین"""
        if not request.user.is_authenticated:
            return Response(
                {"detail": "ابتدا وارد حساب کاربری شوید"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        session_key = request.session.session_key
        if not session_key:
            return Response({"detail": "سبدی برای ادغام وجود ندارد"})

        guest_cart = Cart.objects.filter(
            session_key=session_key,
            user__isnull=True,
            is_active=True,
        ).first()

        if not guest_cart:
            return Response({"detail": "سبدی برای ادغام یافت نشد"})

        user_cart, _ = Cart.objects.get_or_create(
            user=request.user,
            is_active=True,
        )

        with transaction.atomic():
            for item in guest_cart.items.select_for_update():
                existing_item = user_cart.items.filter(product=item.product).first()

                if existing_item:
                    existing_item.quantity += item.quantity
                    existing_item.save(update_fields=["quantity"])
                    item.delete()
                else:
                    item.cart = user_cart
                    item.save(update_fields=["cart"])

            guest_cart.is_active = False
            guest_cart.save(update_fields=["is_active"])

        return Response({"message": "سبد خرید با موفقیت ادغام شد"})
