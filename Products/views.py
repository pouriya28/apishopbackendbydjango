# Products/views.py
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.viewsets import ReadOnlyModelViewSet
from rest_framework import filters ,generics,permissions # برای SearchFilter و OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend # برای فیلترهای اختصاصی
from django.db.models import Prefetch,Case, When
from .models import ProductVideo
from .models import Product
from .pagination import ProductPagination
from .serializers.ProductSerializer import ProductSerializer
from .serializers.ProductImageSerializer import ProductImageSerializer
from .filters import ProductFilter
from .serializers.CategorySerializer import CategorySerializer
from .models import Category
from django.contrib.postgres.search import SearchVector, SearchQuery, SearchRank

class ProductViewSet(ReadOnlyModelViewSet):
    serializer_class = ProductSerializer
    pagination_class = ProductPagination
    permission_classes = [AllowAny]
    
    # تنظیم فیلترهای استاندارد (Ordering کماکان از اینجا مدیریت می‌شود)
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_class = ProductFilter  
    ordering_fields = ['price', 'created_at']

    def get_queryset(self):
        # ۱. کوئری پایه با بهینه‌سازی select_related و prefetch_related
        queryset = Product.objects.filter(available=True).select_related(
            'category', 
            'cover_image'
        ).prefetch_related(
            Prefetch(
                'videos', 
                queryset=ProductVideo.objects.filter(is_active=True).order_by('order')
            )
        )

        # ۲. پیاده‌سازی جستجوی هوشمند PostgreSQL
        search_query = self.request.query_params.get('search')
        if search_query:
            # وزن‌دهی: نام محصول (A) اولویت بیشتری نسبت به توضیحات (B) دارد
            vector = SearchVector('name', weight='A') + SearchVector('description', weight='B')
            query = SearchQuery(search_query)
            
            queryset = queryset.annotate(
                rank=SearchRank(vector, query)
            ).filter(rank__gte=0.05).order_by('-rank') 
            # نکته: رتبه 0.05 حساسیت را کمی کمتر می‌کند تا نتایج بیشتری شامل شود

        return queryset

    @action(detail=True, methods=["get"], url_path="images")
    def images(self, request, pk=None):
        product = self.get_object()
        images = product.gallery_images.all().order_by("order")
        serializer = ProductImageSerializer(
            images, many=True, context={"request": request}
        )
        return Response(serializer.data)
    @action(detail=False, methods=['get'], url_path='by-ids')
    def by_ids(self, request):
        ids_param = request.query_params.get('ids', '')
        if not ids_param:
            return Response([])

        # تبدیل رشته "1,2,3" به لیست ['1', '2', '3']
        ids_list = [pk for pk in ids_param.split(',') if pk.isdigit()]
        
        if not ids_list:
            return Response([])

        # گرفتن محصولات
        queryset = Product.objects.filter(id__in=ids_list, available=True).select_related(
            'category', 'cover_image'
        )

        # نکته مهم: حفظ ترتیب بر اساس ورودی (اولین آیدی در لیست، اولین خروجی باشد)
        
        preserved = Case(*[When(pk=pk, then=pos) for pos, pk in enumerate(ids_list)])
        
        queryset = queryset.order_by(preserved)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)    

class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]