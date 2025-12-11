from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login as auth_login, logout as auth_logout, authenticate
from .models import Product, Category
import os


def get_image_url(image_path):
    """Convert database image path to static URL."""
    if not image_path:
        return '/static/img/book-placeholder.png'
    filename = os.path.basename(str(image_path).replace('\\', '/'))
    return f'/static/img/{filename}'


def home_page(request):
    products = list(Product.objects.all()[:9])
    for p in products:
        p.image_url = get_image_url(p.image)
    context = {
        'products': products,
        'title': 'Trang chủ MyBooks',
        'description': 'Cửa hàng sách thời thượng — sách giáo khoa, văn học, kỹ năng sống.',
        'total_products': Product.objects.count()
    }
    return render(request, 'main/home.html', context)


def about_page(request):
    context = {
        'title': 'Giới thiệu',
        'description': 'Website được xây dựng bằng Django'
    }
    return render(request, 'main/about.html', context)


def search(request):
    q = request.GET.get('q', '').strip()
    products = []
    if q:
        qs = Product.objects.filter(name__icontains=q) | Product.objects.filter(description__icontains=q)
        products = list(qs)
        for p in products:
            p.image_url = get_image_url(p.image)
    context = {
        'query': q,
        'products': products,
    }
    return render(request, 'main/search.html', context)


def cart(request):
    # simple session-based cart: {product_id: quantity}
    cart = request.session.get('cart', {})
    # support adding via ?add=ID
    add_id = request.GET.get('add')
    if add_id:
        cart[str(add_id)] = cart.get(str(add_id), 0) + 1
        request.session['cart'] = cart

    cart_items = []
    total = 0
    for pid, qty in cart.items():
        try:
            product = Product.objects.get(pk=int(pid))
        except Product.DoesNotExist:
            continue
        # Thêm image_url cho product
        product.image_url = get_image_url(product.image)
        item_total = product.price * int(qty)
        total += item_total
        cart_items.append({'product': product, 'quantity': int(qty), 'total_price': item_total})

    context = {
        'cart_items': cart_items,
        'cart_total': total,
    }
    return render(request, 'main/cart.html', context)


def cart_update(request):
    """Cập nhật số lượng sản phẩm trong giỏ hàng."""
    from django.http import JsonResponse
    
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        action = request.POST.get('action')  # 'increase' hoặc 'decrease'
        
        cart = request.session.get('cart', {})
        
        if product_id and str(product_id) in cart:
            current_qty = int(cart.get(str(product_id), 1))
            
            if action == 'increase':
                new_qty = current_qty + 1
            elif action == 'decrease':
                new_qty = max(1, current_qty - 1)
            else:
                new_qty = current_qty
            
            cart[str(product_id)] = new_qty
            request.session['cart'] = cart
            request.session.modified = True
            
            # Tính toán giá và tổng
            try:
                product = Product.objects.get(pk=int(product_id))
                item_total = product.price * new_qty
                
                # Tính tổng giỏ hàng
                cart_total = 0
                for pid, qty in cart.items():
                    try:
                        p = Product.objects.get(pk=int(pid))
                        cart_total += p.price * int(qty)
                    except:
                        pass
                
                return JsonResponse({
                    'success': True, 
                    'quantity': new_qty,
                    'item_total': item_total,
                    'cart_total': cart_total
                })
            except Product.DoesNotExist:
                return JsonResponse({'success': False, 'error': 'Product not found'})
    
    return JsonResponse({'success': False})


def cart_remove(request, product_id):
    """Xóa sản phẩm khỏi giỏ hàng."""
    from django.http import JsonResponse
    
    cart = request.session.get('cart', {})
    
    if str(product_id) in cart:
        del cart[str(product_id)]
        request.session['cart'] = cart
        request.session.modified = True
    
    # Redirect back to cart page
    return redirect('cart')


def checkout(request):
    from .models import Order, Order_detail
    import uuid
    from django.contrib import messages
    
    # Lấy cart items
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0
    for pid, qty in cart.items():
        try:
            product = Product.objects.get(pk=int(pid))
        except Product.DoesNotExist:
            continue
        product.image_url = get_image_url(product.image)
        item_total = product.price * int(qty)
        total += item_total
        cart_items.append({'product': product, 'quantity': int(qty), 'subtotal': item_total})
    
    if request.method == 'POST':
        # Lấy thông tin từ form
        full_name = request.POST.get('full_name', '')
        phone = request.POST.get('phone', '')
        email = request.POST.get('email', '')
        address = request.POST.get('address', '')
        note = request.POST.get('note', '')
        payment_method = request.POST.get('payment_method', 'cod')
        
        if cart_items:
            # Tạo mã đơn hàng
            order_code = f"ORD-{uuid.uuid4().hex[:8].upper()}"
            
            # Lấy user_id nếu đã đăng nhập
            current_user_id = 0
            if request.user.is_authenticated:
                current_user_id = request.user.id
            
            # Tạo đơn hàng mới với các field riêng biệt
            order = Order.objects.create(
                code=order_code,
                status='pending',
                user_id=current_user_id,
                customer_name=full_name,
                customer_phone=phone,
                customer_email=email,
                customer_address=address,
                customer_note=note,
                payment_method=payment_method
            )
            
            # Tạo chi tiết đơn hàng
            for item in cart_items:
                Order_detail.objects.create(
                    order_id=str(order.id),
                    product_id=str(item['product'].id),
                    quantity=str(item['quantity']),
                    price=str(item['product'].price)
                )
            
            # Xóa giỏ hàng
            request.session['cart'] = {}
            
            # Redirect về trang chủ với thông báo
            return render(request, 'main/checkout_success.html', {
                'order_code': order_code,
                'full_name': full_name
            })
    
    return render(request, 'main/checkout.html', {'cart_items': cart_items, 'cart_total': total})


def categories(request):
    cats = Category.objects.all()
    context = {'categories': cats}
    return render(request, 'main/category_list.html', context)


def category(request, cat_id):
    category = get_object_or_404(Category, pk=cat_id)
    # since Product has no FK, do a simple name-based filter as a placeholder
    products = list(Product.objects.filter(name__icontains=category.name))
    for p in products:
        p.image_url = get_image_url(p.image)
    context = {'category': category, 'products': products}
    return render(request, 'main/category.html', context)


def product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.image_url = get_image_url(product.image)
    # increment view count
    try:
        product.view = (product.view or 0) + 1
        product.save()
    except Exception:
        pass
    context = {'product': product}
    return render(request, 'main/product.html', context)


def register(request):
    from .models import User as CustomUser
    
    if request.method == 'POST':
        email = request.POST.get('email', '')
        password = request.POST.get('password', '')
        password_confirm = request.POST.get('password_confirm', '')
        
        errors = []
        
        if not email:
            errors.append('Email không được để trống.')
        if not password:
            errors.append('Mật khẩu không được để trống.')
        if password != password_confirm:
            errors.append('Mật khẩu xác nhận không khớp.')
        
        # Kiểm tra email đã tồn tại chưa
        if CustomUser.objects.filter(email=email).exists():
            errors.append('Email này đã được đăng ký.')
        
        if not errors:
            # Tạo user mới với mật khẩu không mã hóa
            CustomUser.objects.create(
                email=email,
                password=password,  # Lưu plain password
                role='user'
            )
            # Hiển thị thông báo thành công
            return render(request, 'main/register.html', {'success': True, 'registered_email': email})
        
        return render(request, 'main/register.html', {'errors': errors, 'email': email})
    
    return render(request, 'main/register.html')


def login_view(request):
    from .models import User as CustomUser
    from django.contrib.auth import authenticate, login as auth_login
    
    # Nếu đã có custom user session thì redirect
    if request.session.get('custom_user_id'):
        if request.session.get('custom_user_role') == 'admin':
            return redirect(reverse('admin_dashboard'))
        return redirect(reverse('home'))
    
    # Nếu Django user đã đăng nhập
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect(reverse('admin_dashboard'))
        return redirect(reverse('home'))
    
    error_message = None
    if request.method == 'POST':
        email = request.POST.get('username', '')  # username field nhưng là email
        password = request.POST.get('password', '')
        
        # Thử đăng nhập với Django User (cho admin)
        django_user = authenticate(request, username=email, password=password)
        if django_user is not None:
            auth_login(request, django_user)
            # Nếu là staff/admin thì redirect về dashboard
            if django_user.is_staff:
                return redirect(reverse('admin_dashboard'))
            next_url = request.GET.get('next', reverse('home'))
            return redirect(next_url)
        
        # Kiểm tra với bảng users tùy chỉnh
        try:
            custom_user = CustomUser.objects.get(email=email, password=password)
            # Nếu tìm thấy, đăng nhập thành công
            # Lưu thông tin user vào session
            request.session['custom_user_id'] = custom_user.id
            request.session['custom_user_email'] = custom_user.email
            request.session['custom_user_role'] = custom_user.role
            
            # Nếu role là admin thì redirect về dashboard
            if custom_user.role == 'admin':
                return redirect(reverse('admin_dashboard'))
            
            next_url = request.GET.get('next', reverse('home'))
            return redirect(next_url)
        except CustomUser.DoesNotExist:
            error_message = 'Email hoặc mật khẩu không đúng.'
    
    return render(request, 'main/login.html', {'error_message': error_message})


def logout_view(request):
    auth_logout(request)
    # Xóa custom user session
    if 'custom_user_id' in request.session:
        del request.session['custom_user_id']
    if 'custom_user_email' in request.session:
        del request.session['custom_user_email']
    if 'custom_user_role' in request.session:
        del request.session['custom_user_role']
    return redirect(reverse('home'))


# ======================= CUSTOM ADMIN VIEWS =======================

def admin_required(view_func):
    """Decorator để kiểm tra quyền admin."""
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(reverse('login') + '?next=' + request.path)
        if not request.user.is_staff:
            return redirect(reverse('home'))
        return view_func(request, *args, **kwargs)
    return wrapper


@admin_required
def admin_dashboard(request):
    """Trang dashboard admin với thống kê."""
    from .models import Product, Category, Order, Order_detail, User as CustomUser
    from django.db.models import Sum, Count
    
    # Thống kê tổng quan
    total_products = Product.objects.count()
    total_categories = Category.objects.count()
    total_orders = Order.objects.count()
    total_users = CustomUser.objects.count()
    
    # Tính tổng doanh thu
    total_revenue = 0
    order_details = Order_detail.objects.all()
    for detail in order_details:
        try:
            total_revenue += float(detail.price) * int(detail.quantity)
        except:
            pass
    
    # Đơn hàng theo trạng thái
    pending_orders = Order.objects.filter(status='pending').count()
    completed_orders = Order.objects.filter(status='delivered').count()
    
    # Sản phẩm mới nhất
    recent_products = Product.objects.all().order_by('-id')[:5]
    for p in recent_products:
        p.image_url = get_image_url(p.image)
    
    # Đơn hàng mới nhất
    recent_orders = Order.objects.all().order_by('-id')[:5]
    for order in recent_orders:
        # Parse customer info
        try:
            parts = order.user_id.split('|')
            order.customer_name = parts[0] if parts else 'N/A'
        except:
            order.customer_name = 'N/A'
        # Tính tổng tiền
        details = Order_detail.objects.filter(order_id=str(order.id))
        order.total = sum(float(d.price) * int(d.quantity) for d in details)
    
    context = {
        'total_products': total_products,
        'total_categories': total_categories,
        'total_orders': total_orders,
        'total_users': total_users,
        'total_revenue': total_revenue,
        'pending_orders': pending_orders,
        'completed_orders': completed_orders,
        'recent_products': recent_products,
        'recent_orders': recent_orders,
    }
    return render(request, 'main/admin/dashboard.html', context)


@admin_required
def admin_products(request):
    """Danh sách sản phẩm."""
    from .models import Product, Category
    products = Product.objects.all().order_by('-id')
    categories = Category.objects.all()
    
    for p in products:
        p.image_url = get_image_url(p.image)
        # Lấy tên danh mục
        try:
            cat = Category.objects.get(pk=p.category_id)
            p.category_name = cat.name
        except:
            p.category_name = '-'
    
    return render(request, 'main/admin/products.html', {
        'products': products,
        'categories': categories,
    })


@admin_required
def admin_product_add(request):
    """Thêm sản phẩm mới."""
    from .models import Product, Category
    categories = Category.objects.all()
    
    if request.method == 'POST':
        product = Product(
            name=request.POST.get('name', ''),
            description=request.POST.get('description', ''),
            image=request.POST.get('image', ''),
            price=request.POST.get('price', 0),
            quantity=request.POST.get('quantity', 0),
            category_id=request.POST.get('category_id', 0),
            view=0
        )
        product.save()
        return redirect('admin_products')
    
    return render(request, 'main/admin/product_form.html', {
        'categories': categories,
        'action': 'add',
    })


@admin_required
def admin_product_edit(request, pk):
    """Sửa sản phẩm."""
    from .models import Product, Category
    product = get_object_or_404(Product, pk=pk)
    categories = Category.objects.all()
    
    if request.method == 'POST':
        product.name = request.POST.get('name', '')
        product.description = request.POST.get('description', '')
        product.image = request.POST.get('image', '')
        product.price = request.POST.get('price', 0)
        product.quantity = request.POST.get('quantity', 0)
        product.category_id = request.POST.get('category_id', 0)
        product.save()
        return redirect('admin_products')
    
    product.image_url = get_image_url(product.image)
    return render(request, 'main/admin/product_form.html', {
        'product': product,
        'categories': categories,
        'action': 'edit',
    })


@admin_required
def admin_product_delete(request, pk):
    """Xóa sản phẩm."""
    from .models import Product
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.delete()
    return redirect('admin_products')


@admin_required
def admin_categories(request):
    """Danh sách danh mục."""
    from .models import Category, Product
    categories = Category.objects.all().order_by('-id')
    
    for cat in categories:
        cat.product_count = Product.objects.filter(category_id=cat.id).count()
    
    return render(request, 'main/admin/categories.html', {'categories': categories})


@admin_required
def admin_category_add(request):
    """Thêm danh mục."""
    from .models import Category
    
    if request.method == 'POST':
        category = Category(name=request.POST.get('name', ''))
        category.save()
        return redirect('admin_categories')
    
    return render(request, 'main/admin/category_form.html', {'action': 'add'})


@admin_required
def admin_category_edit(request, pk):
    """Sửa danh mục."""
    from .models import Category
    category = get_object_or_404(Category, pk=pk)
    
    if request.method == 'POST':
        category.name = request.POST.get('name', '')
        category.save()
        return redirect('admin_categories')
    
    return render(request, 'main/admin/category_form.html', {
        'category': category,
        'action': 'edit',
    })


@admin_required
def admin_category_delete(request, pk):
    """Xóa danh mục."""
    from .models import Category
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        category.delete()
    return redirect('admin_categories')


@admin_required
def admin_orders(request):
    """Danh sách đơn hàng."""
    from .models import Order, Order_detail
    orders = Order.objects.all().order_by('-id')
    
    for order in orders:
        # Tính tổng tiền và số lượng
        details = Order_detail.objects.filter(order_id=str(order.id))
        order.total = sum(float(d.price) * int(d.quantity) for d in details)
        order.item_count = sum(int(d.quantity) for d in details)
    
    return render(request, 'main/admin/orders.html', {'orders': orders})


@admin_required
def admin_order_detail(request, pk):
    """Chi tiết đơn hàng."""
    from .models import Order, Order_detail, Product
    order = get_object_or_404(Order, pk=pk)
    
    # Lấy chi tiết đơn hàng
    details = Order_detail.objects.filter(order_id=str(pk))
    order_items = []
    total = 0
    
    for detail in details:
        try:
            product = Product.objects.get(pk=int(detail.product_id))
            product.image_url = get_image_url(product.image)
        except:
            product = None
        
        subtotal = float(detail.price) * int(detail.quantity)
        total += subtotal
        
        order_items.append({
            'product': product,
            'quantity': detail.quantity,
            'price': detail.price,
            'subtotal': subtotal,
        })
    
    order.total = total
    
    return render(request, 'main/admin/order_detail.html', {
        'order': order,
        'order_items': order_items,
    })


@admin_required
def admin_order_update(request, pk):
    """Cập nhật trạng thái đơn hàng."""
    from .models import Order
    order = get_object_or_404(Order, pk=pk)
    
    if request.method == 'POST':
        order.status = request.POST.get('status', order.status)
        order.save()
    
    return redirect('admin_order_detail', pk=pk)


@admin_required
def admin_users(request):
    """Danh sách người dùng."""
    from .models import User as CustomUser
    users = CustomUser.objects.all().order_by('-id')
    return render(request, 'main/admin/users.html', {'users': users})


@admin_required
def admin_user_add(request):
    """Thêm người dùng mới."""
    from .models import User as CustomUser
    
    if request.method == 'POST':
        email = request.POST.get('email', '')
        password = request.POST.get('password', '')
        role = request.POST.get('role', 'user')
        
        # Kiểm tra email đã tồn tại chưa
        if CustomUser.objects.filter(email=email).exists():
            return render(request, 'main/admin/user_form.html', {
                'action': 'add',
                'error': 'Email này đã được sử dụng.',
                'form_email': email,
                'form_role': role
            })
        
        CustomUser.objects.create(
            email=email,
            password=password,
            role=role
        )
        return redirect('admin_users')
    
    return render(request, 'main/admin/user_form.html', {'action': 'add'})


@admin_required
def admin_user_edit(request, pk):
    """Sửa người dùng."""
    from .models import User as CustomUser
    edit_user = get_object_or_404(CustomUser, pk=pk)
    
    if request.method == 'POST':
        email = request.POST.get('email', '')
        password = request.POST.get('password', '')
        role = request.POST.get('role', 'user')
        
        # Kiểm tra email đã tồn tại (trừ user hiện tại)
        if CustomUser.objects.filter(email=email).exclude(pk=pk).exists():
            return render(request, 'main/admin/user_form.html', {
                'action': 'edit',
                'edit_user': edit_user,
                'error': 'Email này đã được sử dụng.',
            })
        
        edit_user.email = email
        if password:  # Chỉ cập nhật password nếu có nhập
            edit_user.password = password
        edit_user.role = role
        edit_user.save()
        return redirect('admin_users')
    
    return render(request, 'main/admin/user_form.html', {
        'edit_user': edit_user,
        'action': 'edit',
    })


@admin_required
def admin_user_delete(request, pk):
    """Xóa người dùng."""
    from .models import User as CustomUser
    user = get_object_or_404(CustomUser, pk=pk)
    if request.method == 'POST':
        user.delete()
    return redirect('admin_users')
