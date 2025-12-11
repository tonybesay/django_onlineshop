from django.urls import path
from . import views

app_name = "orders"

urlpatterns = [
    path("cart/", views.CartDetailView.as_view(), name="cart_detail"),
    path("add/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("remove/<int:product_id>/", views.remove_from_cart, name="remove_from_cart"),
    path("checkout/", views.checkout, name="checkout"),
    path("<int:pk>/payment/", views.PaymentView.as_view(), name="payment"),
    
    # Historial del usuario
    path("my/", views.MyOrdersListView.as_view(), name="my_orders"),
    path("<int:pk>/", views.OrderDetailView.as_view(), name="order_detail"),

    # Pago simulado (usuario)
    path("<int:pk>/pay/", views.simulate_payment, name="simulate_payment"),

    # Panel staff
    path("manage/", views.StaffOrderListView.as_view(), name="manage_list"),
    path("manage/<int:pk>/", views.StaffOrderDetailView.as_view(), name="manage_detail"),
    path("manage/<int:pk>/status/<str:new_status>/", views.change_order_status, name="change_order_status"),
]