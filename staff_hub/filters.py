import django_filters
from Order.models.order import Order

class StaffOrderFilter(django_filters.FilterSet):
    # ۱. فیلترهای بازه زمانی (تاریخ ثبت سفارش)
    # کاربر می‌تواند سفارش‌های از یک تاریخ تا یک تاریخ خاص را بگیرد
    from_date = django_filters.DateTimeFilter(field_name="created_at", lookup_expr='gte')
    to_date = django_filters.DateTimeFilter(field_name="created_at", lookup_expr='lte')

    # ۲. فیلتر سفارش‌های امروز (بسیار کاربردی برای Staff)
    # Staff فقط با یک چک‌باکس سفارش‌های امروز را می‌بیند
    is_today = django_filters.BooleanFilter(method='filter_today', label="سفارش‌های امروز")

    # ۳. فیلتر بازه قیمتی
    min_price = django_filters.NumberFilter(field_name="total_price", lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name="total_price", lookup_expr='lte')

    # ۴. فیلتر چندگانه برای وضعیت (Status)
    # به Staff اجازه می‌دهد مثلاً همزمان وضعیت‌های 'processing' و 'packed' را فیلتر کند
    status = django_filters.MultipleChoiceFilter(
        choices=Order.StatusChoices.choices if hasattr(Order, 'StatusChoices') else []
    )

    # ۵. فیلتر سفارش‌های بدون کد رهگیری (مخصوص بخش ارسال)
    no_tracking_code = django_filters.BooleanFilter(
        field_name="shipping_tracking_code", 
        lookup_expr='isnull', 
        label="بدون کد رهگیری"
    )

    class Meta:
        model = Order
        fields = ['user__id']

    def filter_today(self, queryset, name, value):
        if value:
            from django.utils import timezone
            now = timezone.now()
            return queryset.filter(
                created_at__year=now.year,
                created_at__month=now.month,
                created_at__day=now.day
            )
        return queryset