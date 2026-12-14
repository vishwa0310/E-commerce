# from django.conf import settings
# from django.conf.urls.static import static
# from django.contrib import admin
# from django.urls import include, path
# from django.views.generic import TemplateView

# page = lambda name: TemplateView.as_view(template_name=name)

# urlpatterns = [
#     path("admin/", admin.site.urls),
#     # ---------- REST APIs ----------
#     path("api/auth/", include("accounts.urls")),
#     path("api/categories/", include("categories.urls")),
#     path("api/products/", include("products.urls")),
#     path("api/cart/", include("cart.urls")),
#     path("api/wishlist/", include("wishlist.urls")),
#     path("api/addresses/", include("addresses.urls")),
#     path("api/orders/", include("orders.urls")),
#     path("api/payments/", include("payments.urls")),
#     path("api/dashboard/", include("dashboard.urls")),
#     # ---------- HTML pages ----------
#     path("", page("home.html"), name="home"),
#     path("products/", page("products.html"), name="products"),
#     path("product/", page("product_detail.html"), name="product-detail"),
#     path("login/", page("login.html"), name="login"),
#     path("register/", page("register.html"), name="register"),
#     path("cart/", page("cart.html"), name="cart"),
#     path("wishlist/", page("wishlist.html"), name="wishlist"),
#     path("checkout/", page("checkout.html"), name="checkout"),
#     path("orders/", page("orders.html"), name="orders"),
#     path("profile/", page("profile.html"), name="profile"),
#     path("dashboard/", page("dashboard.html"), name="dashboard"),
# ]

# if settings.DEBUG:
#     urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)




from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

page = lambda name: TemplateView.as_view(template_name=name)

urlpatterns = [
    path("admin/", admin.site.urls),
    # ---------- REST APIs ----------
    path("api/auth/", include("accounts.urls")),
    path("api/categories/", include("categories.urls")),
    path("api/products/", include("products.urls")),
    path("api/cart/", include("cart.urls")),
    path("api/wishlist/", include("wishlist.urls")),
    path("api/addresses/", include("addresses.urls")),
    path("api/orders/", include("orders.urls")),
    path("api/payments/", include("payments.urls")),
    path("api/dashboard/", include("dashboard.urls")),
    # ---------- HTML pages ----------
    path("", page("home.html"), name="home"),
    path("products/", page("products.html"), name="products"),
    # path("product/", page("product_view.html"), name="product-detail"),
    path("product/", page("product_page.html"), name="product-detail"),
    path("login/", page("login.html"), name="login"),
    path("register/", page("register.html"), name="register"),
    path("cart/", page("cart.html"), name="cart"),
    path("wishlist/", page("wishlist.html"), name="wishlist"),
    path("checkout/", page("checkout_page.html"), name="checkout"),
    path("orders/", page("orders.html"), name="orders"),
    path("profile/", page("profile.html"), name="profile"),
    path("dashboard/", page("dashboard.html"), name="dashboard"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)