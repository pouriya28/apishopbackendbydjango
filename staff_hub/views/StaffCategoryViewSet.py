# staff_hub/views/StaffCategoryViewSet.py
from rest_framework import viewsets
from Products.models import Category
from staff_hub.serializers.staff_category_serializers import CategorySerializer
from staff_hub.permissions import IsStaffUser
from staff_hub.pagination import StaffPagination
class CategoryStaffViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    pagination_class = StaffPagination
    
    permission_classes = [IsStaffUser]