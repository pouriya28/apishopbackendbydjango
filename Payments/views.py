import secrets

from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from Order.models.order import Order

from .models import Transaction


def start_payment(request, order_id):
    """شروع فرآیند پرداخت و ایجاد تراکنش"""
    order = get_object_or_404(Order, id=order_id, user=request.user)

    # جلوگیری از پرداخت مجدد سفارش‌های تکمیل شده
    if order.status != Order.Status.PENDING:
        return redirect(f"http://localhost:5173/dashboard/orders?error=invalid_status")

    # ایجاد تراکنش با مبلغ نهایی سفارش
    pay_transaction = Transaction.objects.create(
        order=order,
        amount=order.final_amount,
        authority=secrets.token_hex(8).upper(),  # کد پیگیری فرضی
    )

    return render(request, "payments/mock_bank.html", {"transaction": pay_transaction})


def payment_callback(request, transaction_id):
    """بازگشت از بانک و آپدیت وضعیت سفارش و تراکنش"""
    status = request.GET.get("status")
    pay_transaction = get_object_or_404(Transaction, id=transaction_id)
    order = pay_transaction.order

    with transaction.atomic():
        if status == "success":
            pay_transaction.status = "success"
            # استفاده از متد مدل شما برای ثبت زمان پرداخت و تغییر وضعیت
            order.change_status(
                new_status=Order.Status.PAID,
                user=order.user,
                note=f"پرداخت موفق آنلاین. کد رهگیری: {pay_transaction.authority}",
            )
            # ست کردن کد رهگیری در مدل Order (فیلدی که در مدل داشتید)
            order.payment_tracking_code = pay_transaction.authority
            order.payment_method = "درگاه تستی"
            order.save(update_fields=["payment_tracking_code", "payment_method"])
        else:
            pay_transaction.status = "failed"
            order.change_status(
                new_status=Order.Status.FAILED,
                user=order.user,
                note="کاربر از پرداخت انصراف داد یا تراکنش ناموفق بود.",
            )

        pay_transaction.save()

    # هدایت به فرانت‌اِند (داشبورد ری‌اکت)
    frontend_url = f"http://localhost:5173/dashboard/orders"
    result_param = "success" if status == "success" else "failed"
    return redirect(f"{frontend_url}?payment={result_param}&order_id={order.id}")
