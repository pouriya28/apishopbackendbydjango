from django.urls import path, include
from rest_framework.routers import DefaultRouter
from staff_hub.views import StaffProductViewSet, StaffCommentViewSet

router = DefaultRouter()
router.register(r"products", StaffProductViewSet, basename="staff-products")
router.register(r"comments", StaffCommentViewSet, basename="staff-comments")

urlpatterns = [
    path("", include(router.urls)),
]