from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from comments.models import Comment
from staff_hub.serializers.comment_serializers import StaffCommentSerializer
from staff_hub.permissions import IsStaffUser
from staff_hub.pagination import StaffPagination

class StaffCommentViewSet(viewsets.ReadOnlyModelViewSet):
    """
    پنل استاف برای کامنت‌ها:
    - مشاهده لیست و جزئیات: ✅
    - تایید: ✅ (از طریق اکشن اختصاصی)
    - حذف: ✅
    - ویرایش متن: ❌ (غیرممکن)
    """
    queryset = Comment.objects.all().order_by("-created_at")
    serializer_class = StaffCommentSerializer
    permission_classes = [IsStaffUser]
    pagination_class = StaffPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["is_approved", "product", "rating"]
    search_fields = ["text", "guest_name", "user__email"]
    ordering_fields = ["created_at", "rating"]

    def destroy(self, request, *args, **kwargs):
        """حذف کامنت"""
        comment = self.get_object()
        comment.delete()
        return Response({"detail": "کامنت با موفقیت حذف شد."}, status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["patch"], url_path="approve")
    def approve(self, request, pk=None):
        """تایید کامنت"""
        comment = self.get_object()
        comment.is_approved = True
        comment.save(update_fields=["is_approved"])
        return Response({"detail": "کامنت تایید شد."}, status=status.HTTP_200_OK)

    @action(detail=True, methods=["patch"], url_path="reject")
    def reject(self, request, pk=None):
        """رد کردن (عدم تایید) کامنت"""
        comment = self.get_object()
        comment.is_approved = False
        comment.save(update_fields=["is_approved"])
        return Response({"detail": "کامنت رد شد."}, status=status.HTTP_200_OK)

    @action(detail=False, methods=["get"], url_path="pending-count")
    def pending_count(self, request):
        """تعداد کامنت‌های در انتظار تایید"""
        count = Comment.objects.filter(is_approved=False).count()
        return Response({"pending_count": count})