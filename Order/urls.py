from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AdminOrderViewSet, CheckoutViewSet, CustomerOrderViewSet

router = DefaultRouter()
# ۱. آدرس مربوط به فرآیند تسویه حساب (Checkout)
# آدرس خروجی: /api/orders/checkout/checkout/
router.register(r"checkout", CheckoutViewSet, basename="checkout")

# ۲. آدرس مربوط به پنل کاربر (لیست و جزئیات سفارشات خود کاربر)
# آدرس خروجی: /api/orders/my-orders/
router.register(r"my-orders", CustomerOrderViewSet, basename="customer-orders")

# ۳. آدرس مربوط به پنل مدیریت (مخصوص ادمین)
# آدرس خروجی: /api/orders/manage/
router.register(r"manage", AdminOrderViewSet, basename="admin-orders")

urlpatterns = [
    path("orders/", include(router.urls)),
]
