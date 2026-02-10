# from rest_framework.request import Request
# from rest_framework.response import Response
# from rest_framework.viewsets import GenericViewSet

from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ReadOnlyModelViewSet

from .models import Product
from .pagination import ProductPagination
from .serializers import ProductSerializer


class ProductViewSet(ReadOnlyModelViewSet):
    queryset = Product.objects.filter(available=True)
    serializer_class = ProductSerializer
    pagination_class = ProductPagination
    permission_classes = [AllowAny]


# class ProductViewSet(GenericViewSet):
#     serializer_class = ProductSerializer
#     pagination_class = ProductPagination

#     def get_queryset(self):
#         """بازگرداندن فقط محصولات ویژه."""
#         return Product.objects.filter(available=True)

#     def list(self, request: Request) -> Response:
#         queryset = self.get_queryset()

#         page = self.paginate_queryset(queryset)
#         if page is not None:
#             serializer = self.get_serializer(
#                 page, many=True, context={"request": request}
#             )
#             return self.get_paginated_response(serializer.data)

#         serializer = self.get_serializer(
#             queryset, many=True, context={"request": request}
#         )
#         return Response(serializer.data)
