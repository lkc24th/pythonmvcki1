from django.db import models
from django.utils import timezone

class Product(models.Model):
    # Django tự động tạo trường 'id' (Primary Key)
    name = models.CharField(max_length=255)
    description = models.TextField()
    image = models.TextField() # Giả sử là ImageField
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.IntegerField(default=0)
    view = models.IntegerField(default=0)
    category_id = models.IntegerField(default=0)

    # *** PHẦN CẦN CHỈNH SỬA ***
    class Meta:
        # Đặt tên bảng cơ sở dữ liệu là 'products'
        db_table = 'products' 
    # **************************
    def __str__(self):
        return self.name

class Category(models.Model):
    # Django tự động tạo trường 'id' (Primary Key)
    name = models.CharField(max_length=255)
    
    # *** PHẦN CẦN CHỈNH SỬA ***
    class Meta:
        # Đặt tên bảng cơ sở dữ liệu là 'products'
        db_table = 'categories' 
    # **************************
    def __str__(self):
        return self.name
    
class User(models.Model):
    # Django tự động tạo trường 'id' (Primary Key)
    email = models.CharField(max_length=255)
    password = models.CharField(max_length=255)
    role = models.CharField(max_length=255)
    # *** PHẦN CẦN CHỈNH SỬA ***
    class Meta:
        db_table = 'users' 
    # **************************
    def __str__(self):
        return self.email or f'User #{self.id}'
    
class Order(models.Model):
    # Django tự động tạo trường 'id' (Primary Key)
    code = models.CharField(max_length=255, blank=True, null=True)
    status = models.CharField(max_length=255, blank=True, null=True)
    user_id = models.IntegerField(default=0)
    # Thông tin khách hàng
    customer_name = models.CharField(max_length=255, blank=True, null=True)
    customer_phone = models.CharField(max_length=50, blank=True, null=True)
    customer_email = models.CharField(max_length=255, blank=True, null=True)
    customer_address = models.TextField(blank=True, null=True)
    customer_note = models.TextField(blank=True, null=True)
    payment_method = models.CharField(max_length=50, blank=True, null=True)
    # *** PHẦN CẦN CHỈNH SỬA ***
    class Meta:
        db_table = 'orders' 
    # **************************
    def __str__(self):
        return self.code or f'Order #{self.id}'
    
class Order_detail(models.Model):
    # Django tự động tạo trường 'id' (Primary Key)
    product_id = models.CharField(max_length=255)
    order_id = models.CharField(max_length=255)
    quantity = models.CharField(max_length=255)
    price = models.CharField(max_length=255)
    # *** PHẦN CẦN CHỈNH SỬA ***
    class Meta:
        db_table = 'order_details' 
    # **************************
    def __str__(self):
        return f'Chi tiết #{self.id} - Đơn {self.order_id}'  