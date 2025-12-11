from .models import Order

def cart_item_count(request):
    """
    Devuelve el número total de items en el carrito actual del usuario autenticado.
    """
    if request.user.is_authenticated:
        cart = Order.objects.filter(user=request.user, status="cart").first()
        if cart:
            return {"cart_count": sum(i.quantity for i in cart.items.all())}
    return {"cart_count": 0}