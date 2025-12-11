from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import TemplateView, ListView, DetailView, View
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.http import HttpResponseForbidden, JsonResponse
from catalog.models import Product
from .models import Order, OrderItem


def _get_or_create_cart(user):
    cart, created = Order.objects.get_or_create(user=user, status="cart")
    return cart

class CartDetailView(LoginRequiredMixin, TemplateView):
    template_name = "orders/cart_detail.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        cart = _get_or_create_cart(self.request.user)
        ctx["cart"] = cart
        return ctx

@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    cart = _get_or_create_cart(request.user)

    # Si ya existe la línea, incrementa cantidad
    item, created = OrderItem.objects.get_or_create(
        order=cart, product=product,
        defaults={"quantity": 1, "price": product.price}
    )
    if not created:
        item.quantity += 1
        item.save()

    # Respuesta JS (AJAX): devolvemos el nuevo contador
    wants_json = request.headers.get("x-requested-with") == "XMLHttpRequest" or "application/json" in request.headers.get("Accept", "")
    if wants_json:
        cart_count = sum(i.quantity for i in cart.items.all())
        cart_total = str(cart.total)
        return JsonResponse({
            "ok": True,
            "product_id": product.id,
            "line_quantity": item.quantity,
            "line_subtotal": str(item.subtotal),
            "cart_count": cart_count,
            "cart_total": cart_total,
            "message": f"«{product.name}» añadido al carrito.",
            "level": "success"
        })
    
    # Fallback clásico con mensajes Django
    messages.success(request, f"«{product.name}» añadido al carrito.")
    return redirect("orders:cart_detail")

@login_required
def remove_from_cart(request, product_id):
    cart = _get_or_create_cart(request.user)
    item = OrderItem.objects.filter(order=cart, product_id=product_id).first()
    removed = False
    if item:
        if item.quantity > 1:
            item.quantity -= 1
            item.save()
        else:
            item.delete()
            removed = True

    wants_json = request.headers.get("x-requested-with") == "XMLHttpRequest" or "application/json" in request.headers.get("Accept", "")
    if wants_json:
        # Recalcular carrito y totales
        cart = _get_or_create_cart(request.user)
        cart_count = sum(i.quantity for i in cart.items.all())
        cart_total = str(cart.total)

        payload = {
            "ok": True,
            "product_id": int(product_id),
            "removed": removed,
            "cart_count": cart_count,
            "cart_total": cart_total,
            "message": "Unidad quitada del carrito." if not removed else "Producto eliminado del carrito.",
            "level": "info"
        }
        # Si la línea sigue existiendo, devolvemos cantidad y subtotal actualizados
        if not removed:
            current = OrderItem.objects.filter(order=cart, product_id=product_id).first()
            if current:
                payload["line_quantity"] = current.quantity
                payload["line_subtotal"] = str(current.subtotal)

        return JsonResponse(payload)
    
    messages.info(request, "Producto eliminado del carrito.")
    return redirect("orders:cart_detail")

@login_required
def checkout(request):
    cart = _get_or_create_cart(request.user)

    if cart.items.count() == 0:
        messages.warning(request, "Tu carrito está vacío.")
        return redirect("orders:cart_detail")

    # Validación simple de stock (no descontamos aún)
    for item in cart.items.select_related("product"):
        if item.quantity > item.product.stock:
            messages.error(request, f"No hay stock suficiente de «{item.product.name}».")
            return redirect("orders:cart_detail")

    # Pasamos a estado 'placed' y redirigimos a la página de pago
    cart.status = "placed"
    cart.save()

    messages.success(request, f"Pedido #{cart.pk} creado. Completa el pago para finalizar.")
    return redirect("orders:payment", pk=cart.pk)

# ---------- Pago de pedido (nuevo flujo) ----------
class PaymentView(LoginRequiredMixin, View):
    template_name = "orders/payment.html"

    def get(self, request, pk):
        order = get_object_or_404(Order, pk=pk, user=request.user)
        if order.status not in {"placed", "paid"}:
            messages.warning(request, "Este pedido no admite pago.")
            return redirect("orders:order_detail", pk=order.pk)
        context = {
            "order": order,
            "methods": [("card", "Tarjeta"), ("transfer", "Transferencia"), ("cod", "Contra reembolso")],
        }
        return render(request, self.template_name, context)

    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk, user=request.user)
        if order.status != "placed":
            messages.error(request, "Solo puedes pagar pedidos en estado 'Realizado'.")
            return redirect("orders:order_detail", pk=order.pk)

        method = request.POST.get("method")
        if method not in {"card", "transfer", "cod"}:
            messages.error(request, "Selecciona un método de pago válido.")
            return redirect("orders:payment", pk=order.pk)

        # Re-validar stock justo antes del pago
        for item in order.items.select_related("product"):
            if item.quantity > item.product.stock:
                messages.error(request, f"Stock insuficiente de «{item.product.name}». Actualiza tu carrito.")
                return redirect("orders:order_detail", pk=order.pk)

        # Descontamos stock ahora y marcamos como pagado
        for item in order.items.select_related("product"):
            p = item.product
            p.stock -= item.quantity
            p.save()
            
        order.payment_method = method
        order.status = "paid"
        order.save()
        messages.success(request, f"Pago simulado completado para el pedido #{order.pk}.")
        return redirect("orders:order_detail", pk=order.pk)

# ---------- Historial del usuario ----------
class MyOrdersListView(LoginRequiredMixin, ListView):
    model = Order
    template_name = "orders/my_orders.html"
    context_object_name = "orders"
    paginate_by = 10

    def get_queryset(self):
        # Excluye el carrito en curso
        return Order.objects.filter(user=self.request.user).exclude(status="cart").order_by("-created_at")

class OrderDetailView(LoginRequiredMixin, DetailView):
    model = Order
    template_name = "orders/order_detail.html"
    context_object_name = "order"

    def dispatch(self, request, *args, **kwargs):
        order = self.get_object()
        # Permite ver si es del usuario o si es staff
        if order.user_id != request.user.id and not request.user.is_staff:
            return HttpResponseForbidden("No tienes permiso para ver este pedido.")
        return super().dispatch(request, *args, **kwargs)

# ---------- Pago simulado para usuario ----------
@login_required
def simulate_payment(request, pk):
    """
    Simula el pago de un pedido "placed" del propio usuario.
    Solo permite transición placed -> paid.
    """
    order = get_object_or_404(Order, pk=pk, user=request.user)
    if request.method != "POST":
        messages.warning(request, "Acción no permitida. Usa POST.")
        return redirect("orders:order_detail", pk=order.pk)

    if order.status != "placed":
        messages.error(request, "Solo puedes pagar pedidos en estado 'Realizado'.")
        return redirect("orders:order_detail", pk=order.pk)

    order.status = "paid"
    order.save()
    messages.success(request, f"Pago simulado completado para el pedido #{order.pk}.")
    return redirect("orders:order_detail", pk=order.pk)

# ---------- Panel staff ----------
def _staff_required(user):
    return user.is_staff

class StaffOrderListView(UserPassesTestMixin, ListView):
    def test_func(self):
        return self.request.user.is_staff
    model = Order
    template_name = "orders/manage_list.html"
    context_object_name = "orders"
    paginate_by = 20

    def get_queryset(self):
        qs = Order.objects.exclude(status="cart").select_related("user").order_by("-created_at")
        # Filtros simples por ?status=paid|placed|sent|cancelled y ?q=username|email
        status = self.request.GET.get("status")
        if status:
            qs = qs.filter(status=status)
        q = self.request.GET.get("q")
        if q:
            qs = qs.filter(user__username__icontains=q) | qs.filter(user__email__icontains=q)
        return qs
    
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["order"] = Order
        return ctx

class StaffOrderDetailView(UserPassesTestMixin, DetailView):
    def test_func(self):
        return self.request.user.is_staff
    model = Order
    template_name = "orders/manage_detail.html"
    context_object_name = "order"

@user_passes_test(_staff_required)
def change_order_status(request, pk, new_status):
    """
    Cambia el estado de un pedido (solo staff). Controlamos transiciones válidas.
    """
    order = get_object_or_404(Order, pk=pk)
    if request.method != "POST":
        messages.warning(request, "Acción no permitida. Usa POST.")
        return redirect("orders:manage_detail", pk=order.pk)

    valid_status = {s for s, _ in Order.STATUS_CHOICES}
    if new_status not in valid_status:
        messages.error(request, "Estado objetivo no válido.")
        return redirect("orders:manage_detail", pk=order.pk)

    # Definimos transiciones válidas
    allowed = {
        "placed": {"paid", "cancelled"},
        "paid": {"sent", "cancelled"},
        "sent": set(),
        "cancelled": set(),
        "cart": set(),
    }
    if new_status in allowed.get(order.status, set()):
        order.status = new_status
        order.save()
        messages.success(request, f"Pedido #{order.pk} actualizado a «{order.get_status_display()}».")
    else:
        messages.error(request, f"No se permite pasar de «{order.get_status_display()}» a «{dict(Order.STATUS_CHOICES).get(new_status, new_status)}».")
    return redirect("orders:manage_detail", pk=order.pk)