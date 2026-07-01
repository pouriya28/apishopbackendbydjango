# staff_hub/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from staff_hub.views import ( StaffProductViewSet,
 StaffCommentViewSet ,
  StaffProductImageViewSet,
   StaffProductVideoViewSet,
   StaffOrderViewSet,
   CategoryStaffViewSet
   )
   

router = DefaultRouter()
router.register(r"products", StaffProductViewSet, basename="staff-products")
router.register(r"comments", StaffCommentViewSet, basename="staff-comments")
router.register(r"product-images", StaffProductImageViewSet, basename="staff-product-image")
router.register(r"product-videos", StaffProductVideoViewSet, basename="staff-product-video")
router.register(r"orders", StaffOrderViewSet, basename="staff-orders")
router.register(r"category", CategoryStaffViewSet, basename="staff-category")
urlpatterns = [
    path("", include(router.urls)),
    path('support/', include('support.urls')),
]
