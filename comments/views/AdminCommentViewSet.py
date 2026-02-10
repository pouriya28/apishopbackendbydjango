# comments/views/AdminCommentViewSet.py
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from comments.models import Comment
from comments.serializers import (
    CommentAdminSerializer,
)


class AdminCommentViewSet(viewsets.ModelViewSet):
    """
    پنل مدیریت: مخصوص مشتری برای تایید و پاسخگویی
    """

    queryset = Comment.objects.all()
    serializer_class = CommentAdminSerializer
    permission_classes = [permissions.IsAdminUser]  # فقط ادمین

    # قابلیت جستجو و فیلتر برای مشتری غیرحرفه ای
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["is_approved", "product", "rating"]
    search_fields = ["text", "guest_name", "user__username"]
    ordering_fields = ["created_at", "rating"]

    @action(detail=True, methods=["patch"], url_path="approve")
    def approve(self, request, pk=None):
        """اکشن سریع برای تایید نظر بدون نیاز به ویرایش کامل"""
        comment = self.get_object()
        comment.is_approved = True
        comment.save()
        return Response({"status": "نظر با موفقیت تایید شد"}, status=status.HTTP_200_OK)

    @action(detail=False, methods=["get"], url_path="pending-count")
    def pending_count(self, request):
        """نمایش تعداد نظرات در انتظار تایید برای نوتیفیکیشن داشبورد"""
        count = Comment.objects.filter(is_approved=False).count()
        return Response({"pending_count": count})
