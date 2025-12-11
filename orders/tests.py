import pytest
from django.contrib.auth.models import User
from catalog.models import Category, Product
from orders.models import Order, OrderItem

@pytest.mark.django_db
def test_add_to_cart_creates_order_and_items(client):
    user = User.objects.create_user(username="tony", password="pass")
    client.login(username="tony", password="pass")
    c = Category.objects.create(name="Hoodies")
    p = Product.objects.create(category=c, name="Hoodie Azul", price=25, stock=10)

    # Añadir al carrito vía vista
    resp = client.get(f"/orders/add/{p.id}/", follow=True)
    assert resp.status_code == 200

    cart = Order.objects.get(user=user, status="cart")
    item = OrderItem.objects.get(order=cart, product=p)
    assert item.quantity == 1
    assert float(cart.total) == 25.0
    
@pytest.mark.django_db
def test_user_can_view_own_order_detail(client):
    user = User.objects.create_user(username="u1", password="p")
    other = User.objects.create_user(username="u2", password="p")
    c = Category.objects.create(name="Cat")
    p = Product.objects.create(category=c, name="Prod", price=10, stock=5)
    order = Order.objects.create(user=user, status="placed")
    OrderItem.objects.create(order=order, product=p, quantity=1, price=10)

    client.login(username="u1", password="p")
    resp = client.get(reverse("orders:order_detail", args=[order.pk]))
    assert resp.status_code == 200

    client.logout()
    client.login(username="u2", password="p")
    resp = client.get(reverse("orders:order_detail", args=[order.pk]))
    assert resp.status_code in (403, 302)  # Forbid or redirect depending on middleware

@pytest.mark.django_db
def test_simulate_payment_only_when_placed(client):
    user = User.objects.create_user(username="u", password="p")
    c = Category.objects.create(name="Cat")
    p = Product.objects.create(category=c, name="Prod", price=10, stock=5)
    order = Order.objects.create(user=user, status="placed")
    OrderItem.objects.create(order=order, product=p, quantity=1, price=10)

    client.login(username="u", password="p")
    url = reverse("orders:simulate_payment", args=[order.pk])
    resp = client.post(url, follow=True)
    order.refresh_from_db()
    assert resp.status_code == 200
    assert order.status == "paid"

@pytest.mark.django_db
def test_staff_can_change_status_with_valid_transition(client):
    staff = User.objects.create_user(username="staff", password="p", is_staff=True)
    user = User.objects.create_user(username="u", password="p")
    c = Category.objects.create(name="Cat")
    p = Product.objects.create(category=c, name="Prod", price=10, stock=5)
    order = Order.objects.create(user=user, status="paid")
    OrderItem.objects.create(order=order, product=p, quantity=1, price=10)

    client.login(username="staff", password="p")
    url = reverse("orders:change_order_status", args=[order.pk, "sent"])
    resp = client.post(url, follow=True)
    order.refresh_from_db()
    assert resp.status_code == 200
    assert order.status == "sent"