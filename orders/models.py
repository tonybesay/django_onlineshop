from django.db import models
from django.conf import settings
from django.utils import timezone
from catalog.models import Product

class Order(models.Model):
    STATUS_CHOICES = [
        ("cart", "Carrito"),
        ("placed", "Realizado"),
        ("paid", "Pagado (simulado)"),
        ("sent", "Enviado"),
        ("cancelled", "Cancelado"),
    ]
    PAYMENT_CHOICES = [
        ("card", "Tarjeta"),
        ("transfer", "Transferencia bancaria"),
        ("cod", "Contra reembolso"),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="cart")
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES, blank=True, null=True, verbose_name="Método de pago")
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order #{self.pk} ({self.get_status_display()})"

    @property
    def total(self):
        return sum(item.subtotal for item in self.items.all())


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="order_items")
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)  # precio unitario en el momento

    class Meta:
        unique_together = ("order", "product")  # Un producto por línea
        verbose_name = "Línea de pedido"
        verbose_name_plural = "Líneas de pedido"

    def __str__(self):
        return f"{self.product} x {self.quantity}"

    @property
    def subtotal(self):
        return self.quantity * self.price