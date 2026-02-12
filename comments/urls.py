# comment/urls.py
from django.urls import include, path
from rest_framework.routers import DefaultRouter

# حالا این خط به جای فایل، کلاس را از __init__.py می‌گیرد
from .views import AdminCommentViewSet, CommentViewSet

router = DefaultRouter()
router.register(r"public", CommentViewSet, basename="comment-public")
router.register(r"admin", AdminCommentViewSet, basename="comment-admin")

urlpatterns = [
    path("", include(router.urls)),
]
