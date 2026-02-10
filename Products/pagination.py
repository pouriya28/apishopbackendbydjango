from rest_framework.pagination import PageNumberPagination


class ProductPagination(PageNumberPagination):
    page_size = 15  # تعداد آیتم در هر صفحه
    page_size_query_param = "page_size"
    max_page_size = 50
