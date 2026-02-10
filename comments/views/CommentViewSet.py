# comments/views/CommentViewSet.py
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from comments.models import Comment
from comments.serializers import (
    CommentCreateSerializer,
    CommentSerializer,
)


# ۱. بخش کاربران سایت (Public API)
class CommentViewSet(viewsets.ModelViewSet):
    """
    مشاهده نظرات تایید شده و ثبت نظر توسط کاربر/مهمان
    """

    queryset = Comment.objects.filter(is_approved=True, parent=None)

    def get_serializer_class(self):
        if self.action == "create":
            return CommentCreateSerializer
        return CommentSerializer

    def get_permissions(self):
        if self.action == "create":
            # همه (حتی مهمان) می‌توانند نظر ثبت کنند
            return [permissions.AllowAny()]
        return [permissions.AllowAny()]

    def get_queryset(self):
        # فقط نظرات مربوط به یک محصول خاص را برگردان (اگر در کوئری بود)
        product_id = self.request.query_params.get("product")
        if product_id:
            return self.queryset.filter(product_id=product_id)
        return self.queryset


# ۲. بخش مدیریت (Staff Dashboard API
