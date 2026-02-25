from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ProductViewSet, CategoryListView

router = DefaultRouter()
router.register(r"", ProductViewSet, basename="products")

urlpatterns = [
    path("categories/", CategoryListView.as_view(), name="category-list"),
    path("", include(router.urls)),
]
