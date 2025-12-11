from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_page, name='home'),
    path('about/', views.about_page, name='about'),
    path('search/', views.search, name='search'),
    path('cart/', views.cart, name='cart'),
    path('cart/update/', views.cart_update, name='cart_update'),
    path('cart/remove/<int:product_id>/', views.cart_remove, name='cart_remove'),
    path('checkout/', views.checkout, name='checkout'),
    path('category/', views.categories, name='categories'),
    path('category/<int:cat_id>/', views.category, name='category'),
    path('product/<int:pk>/', views.product, name='product'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Custom Admin URLs
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/products/', views.admin_products, name='admin_products'),
    path('dashboard/products/add/', views.admin_product_add, name='admin_product_add'),
    path('dashboard/products/edit/<int:pk>/', views.admin_product_edit, name='admin_product_edit'),
    path('dashboard/products/delete/<int:pk>/', views.admin_product_delete, name='admin_product_delete'),
    path('dashboard/categories/', views.admin_categories, name='admin_categories'),
    path('dashboard/categories/add/', views.admin_category_add, name='admin_category_add'),
    path('dashboard/categories/edit/<int:pk>/', views.admin_category_edit, name='admin_category_edit'),
    path('dashboard/categories/delete/<int:pk>/', views.admin_category_delete, name='admin_category_delete'),
    path('dashboard/orders/', views.admin_orders, name='admin_orders'),
    path('dashboard/orders/<int:pk>/', views.admin_order_detail, name='admin_order_detail'),
    path('dashboard/orders/update/<int:pk>/', views.admin_order_update, name='admin_order_update'),
    path('dashboard/users/', views.admin_users, name='admin_users'),
    path('dashboard/users/add/', views.admin_user_add, name='admin_user_add'),
    path('dashboard/users/edit/<int:pk>/', views.admin_user_edit, name='admin_user_edit'),
    path('dashboard/users/delete/<int:pk>/', views.admin_user_delete, name='admin_user_delete'),
]
