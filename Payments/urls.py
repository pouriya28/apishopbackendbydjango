from django.urls import path

from . import views

urlpatterns = [
    path("pay/<uuid:order_id>/", views.start_payment, name="start_payment"),
    path(
        "callback/<uuid:transaction_id>/",
        views.payment_callback,
        name="payment_callback",
    ),
]
