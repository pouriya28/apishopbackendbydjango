from rest_framework import serializers
from Order.models.order import Order
from Order.models.order_item import OrderItem 
# از فایلی که قبلاً با هم نوشتیم، تاریخچه را هم می‌آوریم
from Order.serializers.order_status import OrderStatusHistorySerializer 

class StaffOrderItemSerializer(serializers.ModelSerializer):
    """نمایش جزئیات آیتم‌های سفارش (نام محصول و قیمت زمان خرید)"""
    product_name = serializers.ReadOnlyField(source='product.name')
    # در مدل تو فیلد قیمت آیتم 'price' نام دارد
    total_item_price = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = ['id', 'product_name', 'price', 'quantity', 'total_item_price']

    def get_total_item_price(self, obj):
        return obj.price * obj.quantity

class StaffOrderSerializer(serializers.ModelSerializer):
    """سریالایزر هماهنگ با مدل Order برای پنل Staff"""
    
    # استفاده از متد total_price که در مدل بصورت @property تعریف کردی
    total_amount = serializers.DecimalField(source='total_price', max_digits=12, decimal_places=2, read_only=True)
    final_payable = serializers.DecimalField(source='final_amount', max_digits=12, decimal_places=2, read_only=True)
    
    # نمایش لیست آیتم‌ها (با استفاده از related_name="items" در مدل)
    items = StaffOrderItemSerializer(many=True, read_only=True)
    
    # نمایش تاریخچه تغییرات وضعیت
    status_history = OrderStatusHistorySerializer(many=True, read_only=True)
    
    # وضعیت به صورت متنی (مثلاً "پرداخت شده" به جای "paid")
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 
            'order_number', 
            'status', 
            'status_display',
            'status_history',
            
            # اطلاعات مشتری (مستقیم از مدل Order)
            'full_name', 
            'phone_number', 
            'email',
            
            # اطلاعات آدرس (مستقیم از مدل Order)
            'province', 
            'city', 
            'address', 
            'postal_code',
            
            # مبالغ و مالی
            'total_amount',
            'discount_amount', 
            'shipping_cost', 
            'final_payable',
            'payment_method',
            'payment_tracking_code',
            
            # زمان‌ها
            'created_at',
            'paid_at',
            'shipped_at',
            'items'
        ]