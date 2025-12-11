from django.contrib import admin
from django.utils.html import format_html
from unfold.admin import ModelAdmin
from unfold.decorators import display
from .models import Product, Category, User, Order, Order_detail


def environment_callback(request):
    """Callback để hiển thị môi trường."""
    return ["MyBooks", "success"]


@admin.register(Product)
class ProductAdmin(ModelAdmin):
    list_display = ['id', 'display_image', 'name', 'display_price', 'quantity', 'category_name', 'view']
    list_display_links = ['id', 'name']
    search_fields = ['name', 'description']
    list_per_page = 20
    ordering = ['-id']
    
    fieldsets = (
        ('Thông tin sản phẩm', {
            'fields': ('name', 'description', 'image'),
            'classes': ['tab'],
        }),
        ('Giá & Số lượng', {
            'fields': ('price', 'quantity', 'category_id'),
            'classes': ['tab'],
        }),
        ('Thống kê', {
            'fields': ('view',),
            'classes': ['tab'],
        }),
    )
    
    @display(description="Ảnh", ordering="image")
    def display_image(self, obj):
        if obj.image:
            # Check if it's a URL or file path
            if obj.image.startswith('http'):
                img_url = obj.image
            else:
                img_url = f'/static/img/{obj.image}'
            return format_html(
                '<img src="{}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 8px; border: 1px solid #e5e7eb;" />',
                img_url
            )
        return format_html('<span style="color: #9ca3af;">Không có ảnh</span>')
    
    @display(description="Giá", ordering="price")
    def display_price(self, obj):
        return format_html(
            '<span style="color: #16a34a; font-weight: 600;">{:,.0f}₫</span>',
            float(obj.price)
        )
    
    @display(description="Danh mục")
    def category_name(self, obj):
        try:
            cat = Category.objects.get(pk=obj.category_id)
            return format_html(
                '<span style="background: #dcfce7; color: #166534; padding: 2px 8px; border-radius: 4px; font-size: 12px;">{}</span>',
                cat.name
            )
        except:
            return format_html('<span style="color: #9ca3af;">-</span>')


@admin.register(Category)
class CategoryAdmin(ModelAdmin):
    list_display = ['id', 'name', 'product_count']
    list_display_links = ['id', 'name']
    search_fields = ['name']
    ordering = ['-id']
    
    @display(description="Số sản phẩm")
    def product_count(self, obj):
        count = Product.objects.filter(category_id=obj.id).count()
        return format_html(
            '<span style="background: #dbeafe; color: #1e40af; padding: 2px 10px; border-radius: 9999px; font-size: 12px; font-weight: 500;">{}</span>',
            count
        )


@admin.register(User)
class UserAdmin(ModelAdmin):
    list_display = ['id', 'email', 'display_role', 'created_display']
    list_display_links = ['id', 'email']
    list_filter = ['role']
    search_fields = ['email']
    ordering = ['-id']
    
    fieldsets = (
        ('Thông tin tài khoản', {
            'fields': ('email', 'password'),
        }),
        ('Phân quyền', {
            'fields': ('role',),
        }),
    )
    
    @display(description="Vai trò", ordering="role")
    def display_role(self, obj):
        if obj.role == 'admin':
            return format_html(
                '<span style="background: #fef3c7; color: #b45309; padding: 2px 10px; border-radius: 9999px; font-size: 12px; font-weight: 500;">👑 Admin</span>'
            )
        return format_html(
            '<span style="background: #f3f4f6; color: #374151; padding: 2px 10px; border-radius: 9999px; font-size: 12px; font-weight: 500;">👤 User</span>'
        )
    
    @display(description="Ngày tạo")
    def created_display(self, obj):
        return format_html('<span style="color: #6b7280;">-</span>')


@admin.register(Order)
class OrderAdmin(ModelAdmin):
    list_display = ['id', 'customer_info', 'display_status', 'order_total', 'item_count']
    list_display_links = ['id']
    list_filter = ['status']
    search_fields = ['user_id']
    ordering = ['-id']
    list_per_page = 20
    
    fieldsets = (
        ('Thông tin đơn hàng', {
            'fields': ('user_id', 'status'),
        }),
    )
    
    @display(description="Khách hàng")
    def customer_info(self, obj):
        try:
            parts = obj.user_id.split('|')
            if len(parts) >= 2:
                name = parts[0]
                phone = parts[1]
                return format_html(
                    '<div><strong>{}</strong><br><span style="color: #6b7280; font-size: 12px;">{}</span></div>',
                    name, phone
                )
        except:
            pass
        return format_html('<span>{}</span>', obj.user_id[:30] if obj.user_id else 'N/A')
    
    @display(description="Trạng thái", ordering="status")
    def display_status(self, obj):
        status_styles = {
            'pending': ('⏳ Chờ xử lý', '#fef3c7', '#b45309'),
            'processing': ('🔄 Đang xử lý', '#dbeafe', '#1e40af'),
            'shipped': ('🚚 Đang giao', '#e0e7ff', '#4338ca'),
            'delivered': ('✅ Đã giao', '#dcfce7', '#166534'),
            'cancelled': ('❌ Đã hủy', '#fee2e2', '#dc2626'),
        }
        status = obj.status or 'pending'
        label, bg, color = status_styles.get(status, ('📦 ' + status, '#f3f4f6', '#374151'))
        return format_html(
            '<span style="background: {}; color: {}; padding: 4px 12px; border-radius: 9999px; font-size: 12px; font-weight: 500; white-space: nowrap;">{}</span>',
            bg, color, label
        )
    
    @display(description="Tổng tiền")
    def order_total(self, obj):
        details = Order_detail.objects.filter(order_id=str(obj.id))
        total = sum(float(d.price) * int(d.quantity) for d in details)
        return format_html(
            '<span style="color: #16a34a; font-weight: 700;">{:,.0f}₫</span>',
            total
        )
    
    @display(description="Số SP")
    def item_count(self, obj):
        details = Order_detail.objects.filter(order_id=str(obj.id))
        count = sum(int(d.quantity) for d in details)
        return format_html(
            '<span style="background: #f3f4f6; padding: 2px 8px; border-radius: 4px;">{}</span>',
            count
        )


@admin.register(Order_detail)
class OrderDetailAdmin(ModelAdmin):
    list_display = ['id', 'order_id', 'product_info', 'display_price', 'quantity', 'subtotal']
    list_display_links = ['id']
    list_filter = ['order_id']
    search_fields = ['product_id', 'order_id']
    ordering = ['-id']
    
    @display(description="Sản phẩm")
    def product_info(self, obj):
        try:
            product = Product.objects.get(pk=int(obj.product_id))
            return format_html(
                '<span style="color: #111827;">{}</span>',
                product.name[:40]
            )
        except:
            return format_html('<span style="color: #9ca3af;">SP #{}</span>', obj.product_id)
    
    @display(description="Đơn giá")
    def display_price(self, obj):
        return format_html(
            '<span style="color: #6b7280;">{:,.0f}₫</span>',
            float(obj.price)
        )
    
    @display(description="Thành tiền")
    def subtotal(self, obj):
        total = float(obj.price) * int(obj.quantity)
        return format_html(
            '<span style="color: #16a34a; font-weight: 600;">{:,.0f}₫</span>',
            total
        )


# Customize admin site
admin.site.site_header = "MyBooks Admin"
admin.site.site_title = "MyBooks"
admin.site.index_title = "Quản lý cửa hàng sách"