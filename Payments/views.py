from django.shortcuts import get_object_or_404, redirect
from django.db import transaction as db_transaction
from django.urls import reverse
import secrets

from Order.models.order import Order
from .models import Transaction
from Cart.models import Cart
def start_payment(request, order_id):
    """۱. شروع فرآیند: ثبت تراکنش و هدایت به اکسپرس"""
    order = get_object_or_404(Order, id=order_id)

    # ایجاد رکورد تراکنش
    pay_transaction = Transaction.objects.create(
        order=order,
        amount=order.final_amount,
        authority=secrets.token_hex(8).upper(),
    )

    callback_url = request.build_absolute_uri(
        reverse("payment_callback", kwargs={"transaction_id": pay_transaction.id})
    )

    # هدایت به میکروسرویس اکسپرس (پورت 5000)
    express_url = (
        f"http://localhost:5000/gateway/{pay_transaction.id}"
        f"?amount={int(pay_transaction.amount)}"
        f"&callback_url={callback_url}"
    )
    return redirect(express_url)


from Cart.models import Cart  # حتماً ایمپورت کنید

def payment_callback(request, transaction_id):
    status = request.GET.get("status")
    pay_transaction = get_object_or_404(Transaction, id=transaction_id)
    order = pay_transaction.order

    with db_transaction.atomic():
        if status in ["success", "OK"]:
            pay_transaction.status = "success"
            order.change_status(
                new_status=Order.Status.PAID,
                user=order.user,
                note=f"پرداخت موفقیت‌آمیز. کد رهگیری: {pay_transaction.authority}"
            )
            
            # اصلاح این بخش: پیدا کردن سبد خرید فعال یوزر
            # چون یوزر سفارش داده، پس حتماً سبد خریدی داشته است
            Cart.objects.filter(user=order.user, is_active=True).update(is_active=False)
            
        else:
            pay_transaction.status = "failed"
            order.change_status(
                new_status=Order.Status.FAILED,
                user=order.user,
                note=f"تراکنش ناموفق. وضعیت: {status}"
            )
        
        pay_transaction.save()

    frontend_home_url = "http://localhost:5173"
    return redirect(f"{frontend_home_url}/?status={status}&order_id={order.id}")




#region بخش مربوط به درگاه پرداخت زرین‌پال
#? import requests
#? from django.conf import settings

#? def start_payment(request, order_id):
#?     order = get_object_or_404(Order, id=order_id)
  
#?     # داده‌های درخواستی زرین‌پال
#?     data = {
#?         "merchant_id": settings.ZARINPAL_MERCHANT_ID,
#?         "amount": int(order.final_amount), # مبلغ به تومان (یا ریال بسته به قرارداد)
#?         "currency": "IRT", # تومان
#?         "description": f"سفارش شماره {order.id}",
#?         "callback_url": request.build_absolute_uri(reverse("payment_callback", kwargs={"transaction_id": "0"})), # در ادامه اصلاح می‌شود
#?         "metadata": {"mobile": order.user.phone_number, "email": order.user.email}
#?     }

#?     try:
#?         response = requests.post(settings.ZARINPAL_REQUEST_URL, json=data, timeout=10)
#?         res_data = response.json()
   
#?         if res_data['data'] and res_data['data']['code'] == 100:
#?             authority = res_data['data']['authority']
           
#?             # ایجاد تراکنش در دیتابیس خودمان
#?             pay_transaction = Transaction.objects.create(
#?                 order=order,
#?                 amount=order.final_amount,
#?                 authority=authority, # ذخیره کد زرین‌پال
#?                 status='pending'
#?             )
          
#?             # هدایت کاربر به صفحه پرداخت زرین‌پال
#?             return redirect(f"{settings.ZARINPAL_START_PAY_URL}{authority}")
#?         else:
#?             # نمایش خطا اگر زرین‌پال تایید نکرد
#?             return HttpResponse(f"خطا در ایجاد درگاه: {res_data['errors']}")
        
#?     except requests.exceptions.RequestException as e:
#?         return HttpResponse("خطا در اتصال به درگاه پرداخت.")    

#? def payment_callback(request, transaction_id):
#?     authority = request.GET.get('Authority')
#?     status = request.GET.get('Status')
  
#?     # پیدا کردن تراکنش بر اساس Authority (چون زرین‌پال این را برمی‌گرداند)
#?     pay_transaction = get_object_or_404(Transaction, authority=authority)
#?     order = pay_transaction.order

#?     if status == "OK":
#?         # مرحله اعتبار سنجی (Verify)
#?         verify_data = {
#?             "merchant_id": settings.ZARINPAL_MERCHANT_ID,
#?             "amount": int(pay_transaction.amount),
#?             "authority": authority
#?         }
    
#?         try:
#?             response = requests.post(settings.ZARINPAL_VERIFY_URL, json=verify_data, timeout=10)
#?             res_json = response.json()
#?             res_data = res_json.get('data')
         
#?             # کد 100 یا 101 به معنی موفقیت است
#?             if res_data and res_data['code'] in [100, 101]:
#?                 with db_transaction.atomic():
#?                     pay_transaction.status = "success"
#?                     pay_transaction.ref_id = res_data['ref_id'] # ذخیره شماره پیگیری واقعی
#?                     pay_transaction.save()

#?                     order.change_status(
#?                         new_status=Order.Status.PAID,
#?                         user=order.user,
#?                         note=f"پرداخت موفق. شماره تراکنش: {res_data['ref_id']}"
#?                     )
                  
#?                     if order.cart:
#?                         Cart.objects.filter(user=order.user, is_active=True).update(is_active=False)

#?                 return redirect(f"http://localhost:5173/?status=success&ref_id={res_data['ref_id']}")
#?             else:
#?                 # تراکنش از نظر زرین‌پال معتبر نیست
#?                 error_code = res_json.get('errors', {}).get('code')
#?                 return redirect(f"http://localhost:5173/?status=failed&error={error_code}")

#?         except requests.exceptions.RequestException:
#?             return HttpResponse("خطا در شبکه هنگام تایید تراکنش.")
#?     else:
#?         # کاربر انصراف داده (Status == NOK)
#?         return redirect("http://localhost:5173/?status=cancel")
#endregion