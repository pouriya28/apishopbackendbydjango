# Dashboard/urls.py
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from Dashboard.views.address import UserAddressViewSet
from Dashboard.views.order import UserOrderViewSet

router = DefaultRouter()
router.register(r"addresses", UserAddressViewSet, basename="user-address")
router.register(r"orders", UserOrderViewSet, basename="user-order")

urlpatterns = [
    path("", include(router.urls)),
]
