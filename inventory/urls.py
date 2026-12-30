from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views


urlpatterns = [
    path("low-stock/", views.low_stock, name="low_stock"),
    path("today/", views.today_report, name="today_report"),
    path("month/", views.month_report, name="month_report"),
    path("sales/new/", views.new_sale, name="new_sale"),
    path("sales/<int:pk>/", views.sale_detail, name="sale_detail"),
    path("", views.dashboard, name="dashboard"),
    path("products/", views.product_list, name="product_list"),
    path("sales/", views.sale_list, name="sale_list"),
    path("products/new/", views.add_product, name="add_product"),
    path("products/<int:pk>/edit/", views.edit_product, name="edit_product"),
    path("products/<int:pk>/toggle/", views.toggle_product, name="toggle_product"),
    path("login/", auth_views.LoginView.as_view(template_name="login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)